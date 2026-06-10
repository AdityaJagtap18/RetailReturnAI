import json
import logging
from openai import OpenAI
from backend.app.config import OPENAI_API_KEY, OPENAI_MODEL
from backend.app.models import AIRecommendation

logger = logging.getLogger(__name__)

client = OpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = """You are an expert retail return authorization AI assistant.
Analyze return requests based on customer profile, product details, and store policies.
Always respond with valid JSON in exactly this format:
{
  "decision": "APPROVE" | "DENY" | "REQUEST_INFO",
  "risk_score": <float 0.0 to 1.0>,
  "confidence_score": <float 0.0 to 1.0>,
  "explanation": "<detailed reason for the decision>",
  "next_actions": ["<action1>", "<action2>"]
}
Decision rules:
- APPROVE: Return is within policy, low risk, valid reason
- DENY: Outside return window, policy violation, high fraud risk
- REQUEST_INFO: Missing info, suspicious pattern, borderline case
"""


def get_recommendation(
    customer: dict,
    return_request: dict,
    product: dict,
    reason: dict,
    policies: list[dict]
) -> AIRecommendation:
    """
    Call GPT-3.5-turbo to generate a structured return decision.
    Same pattern as Loan project search_policy.py but with structured JSON output.
    """
    policy_text = "\n\n".join(
        f"[{p['policy_name']}]\n{p['policy_text']}" for p in policies
    )

    user_content = f"""
CUSTOMER PROFILE:
- Name: {customer['name']}
- Loyalty Tier: {customer['loyalty_tier']}
- Total Purchases: ${customer['total_purchases']}
- Return Count: {customer['return_count']}
- Risk Score: {customer['risk_score']}

RETURN REQUEST:
- Product: {product['name']} ({product['category']}) — ${product['price']}
- Brand: {product.get('brand', 'N/A')}
- Purchase Date: {return_request['purchase_date']}
- Return Requested: {return_request['return_requested_date']}
- Item Condition: {return_request['item_condition']}
- Return Reason: {reason['reason_code']} — {reason['reason_description']}
- Auto-approve eligible: {reason['auto_approve_eligible']}
- Product Return Window: {product['return_policy_days']} days

APPLICABLE POLICIES:
{policy_text}

Analyze this return request and provide your decision as JSON.
"""

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_content}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        raw = response.choices[0].message.content
        data = json.loads(raw)
        return AIRecommendation(
            decision=data.get("decision", "REQUEST_INFO"),
            risk_score=float(data.get("risk_score", 0.5)),
            confidence_score=float(data.get("confidence_score", 0.5)),
            explanation=data.get("explanation", ""),
            next_actions=data.get("next_actions", [])
        )
    except Exception as e:
        logger.error("get_recommendation error: %s", e)
        return AIRecommendation(
            decision="REQUEST_INFO",
            risk_score=0.5,
            confidence_score=0.0,
            explanation=f"AI service error: {e}",
            next_actions=["Manual review required"]
        )


def chat_completion(question: str, context: str = "") -> str:
    """
    AI Guru chatbot — answers questions using RAG context.
    Same GPT pattern as Loan search_policy.py.
    """
    messages = [
        {
            "role": "system",
            "content": (
                "You are AI Guru, an intelligent retail return authorization assistant. "
                "Answer customer service questions clearly and concisely using the provided context. "
                "If the answer is not in the context, say so honestly."
            )
        }
    ]

    if context:
        messages.append({
            "role": "user",
            "content": f"Context from return records:\n{context}\n\nQuestion: {question}"
        })
    else:
        messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error("chat_completion error: %s", e)
        return f"AI Guru is temporarily unavailable: {e}"
