import json
import logging
from datetime import date
from backend.app.db import execute_query, read_clob
from backend.app.services import (
    get_customer, get_product, get_reason,
    get_return_request, get_policy_rules
)
from backend.app.openai_service import get_recommendation
from backend.app.vector_service import store_chunks
from backend.app.models import AIRecommendation

logger = logging.getLogger(__name__)

# Loyalty tier risk weights
TIER_WEIGHT = {
    "PLATINUM": 0.1,
    "GOLD":     0.2,
    "SILVER":   0.3,
    "BRONZE":   0.4,
}

CONDITION_WEIGHT = {
    "NEW":  0.1,
    "GOOD": 0.3,
    "FAIR": 0.5,
    "POOR": 0.8,
}


def _calculate_base_risk(customer, return_request) -> float:
    """
    Compute base risk score from customer history and item condition.
    Range: 0.0 (low risk) to 1.0 (high risk)
    """
    purchases = float(customer.total_purchases) or 1.0
    return_ratio = customer.return_count / (purchases / 100)
    return_ratio = min(return_ratio, 1.0)

    tier_risk      = TIER_WEIGHT.get(customer.loyalty_tier, 0.4)
    condition_risk = CONDITION_WEIGHT.get(return_request.item_condition, 0.3)
    history_risk   = float(customer.risk_score)

    base = (return_ratio * 0.3) + (tier_risk * 0.2) + \
           (condition_risk * 0.2) + (history_risk * 0.3)
    return round(min(base, 1.0), 3)


def generate_recommendation(return_id: int, conn) -> AIRecommendation:
    """
    Full recommendation engine:
    1. Load all context from Oracle
    2. Calculate base risk
    3. Call OpenAI for decision
    4. Store explanation as chunks in Oracle Vector store
    5. Persist result back to return_requests
    """
    # 1. Load context
    return_req = get_return_request(return_id, conn)
    customer   = get_customer(return_req.customer_id, conn)
    product    = get_product(return_req.product_id, conn)
    reason     = get_reason(return_req.reason_id, conn)
    policies   = get_policy_rules(product.category, conn)

    # 2. Base risk calculation
    base_risk = _calculate_base_risk(customer, return_req)
    logger.info("Base risk for return %d: %.3f", return_id, base_risk)

    # 3. AI recommendation via OpenAI
    rec = get_recommendation(
        customer=customer.model_dump(),
        return_request=return_req.model_dump(),
        product=product.model_dump(),
        reason=reason.model_dump(),
        policies=[p.model_dump() for p in policies]
    )

    # Blend base risk with AI risk
    blended_risk = round((base_risk * 0.4) + (rec.risk_score * 0.6), 3)
    rec.risk_score = blended_risk

    # 4. Store explanation chunks in Oracle Vector store (for RAG)
    explanation_text = (
        f"Return Request #{return_id}\n"
        f"Customer: {customer.name} ({customer.loyalty_tier})\n"
        f"Product: {product.name} — ${product.price}\n"
        f"Decision: {rec.decision}\n"
        f"Risk Score: {rec.risk_score}\n"
        f"Explanation: {rec.explanation}\n"
        f"Next Actions: {', '.join(rec.next_actions)}"
    )
    try:
        store_chunks(return_id, explanation_text, conn)
    except Exception as e:
        logger.warning("Could not store recommendation chunks: %s", e)

    # 5. Persist result to DB
    next_actions_json = json.dumps(rec.next_actions)
    execute_query(conn,
        """
        UPDATE return_requests SET
            ai_recommendation = :1,
            risk_score        = :2,
            confidence_score  = :3,
            ai_explanation    = :4,
            next_actions      = :5,
            status            = :6
        WHERE return_id = :7
        """,
        [
            rec.decision,
            rec.risk_score,
            rec.confidence_score,
            rec.explanation,
            next_actions_json,
            rec.decision if rec.decision in ("APPROVED", "DENIED") else "REQUEST_INFO",
            return_id
        ]
    )

    logger.info("Recommendation saved for return %d: %s", return_id, rec.decision)
    return rec
