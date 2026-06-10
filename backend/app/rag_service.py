import re
import logging
from backend.app.db import get_connection, read_clob, fetch_one
from backend.app.vector_service import store_chunks, search_similar
from backend.app.openai_service import chat_completion

logger = logging.getLogger(__name__)


def _fetch_return_context(return_id: int, conn) -> str:
    """Build a plain-text summary of a return request for use as RAG context."""
    row = fetch_one(conn, """
        SELECT rr.return_id, rr.status, rr.item_condition,
               rr.purchase_date, rr.return_requested_date,
               rr.ai_recommendation, rr.risk_score, rr.confidence_score,
               rr.ai_explanation,
               c.name AS customer_name, c.loyalty_tier, c.risk_score AS customer_risk,
               p.name AS product_name, p.category, p.price,
               p.return_policy_days,
               rsn.reason_code, rsn.reason_description
        FROM return_requests rr
        JOIN retail_customers c ON c.customer_id = rr.customer_id
        JOIN products p         ON p.product_id  = rr.product_id
        JOIN return_reasons rsn ON rsn.reason_id  = rr.reason_id
        WHERE rr.return_id = :1
    """, [return_id])
    if not row:
        return ""
    explanation = read_clob(row.get("ai_explanation")) or "No AI explanation recorded yet."
    days_since = ""
    try:
        from datetime import date
        delta = (row["return_requested_date"] - row["purchase_date"]).days
        days_since = f"{delta} days after purchase"
    except Exception:
        pass
    return (
        f"Return #{row['return_id']} Summary:\n"
        f"  Status: {row['status']}\n"
        f"  AI Recommendation: {row.get('ai_recommendation') or 'not yet evaluated'}\n"
        f"  Risk Score: {row.get('risk_score') or 'N/A'}\n"
        f"  Confidence: {row.get('confidence_score') or 'N/A'}\n"
        f"  Item Condition: {row['item_condition']}\n"
        f"  Return Reason: {row['reason_code']} — {row['reason_description']}\n"
        f"  Requested: {days_since}\n"
        f"  Customer: {row['customer_name']} ({row['loyalty_tier']}, risk={row['customer_risk']})\n"
        f"  Product: {row['product_name']} ({row['category']}, ${row['price']}, "
        f"{row['return_policy_days']}-day window)\n"
        f"  AI Explanation: {explanation}\n"
    )


def _extract_return_id(question: str) -> int | None:
    """Pull a return ID out of natural-language questions like 'return #3' or 'return 3'."""
    match = re.search(r'return\s+#?(\d+)', question, re.IGNORECASE)
    return int(match.group(1)) if match else None


def _extract_customer_id(question: str) -> int | None:
    """Pull a customer ID out of questions like 'customer 4' or 'customer #4'."""
    match = re.search(r'customer\s+#?(\d+)', question, re.IGNORECASE)
    return int(match.group(1)) if match else None


def _fetch_customer_context(customer_id: int, conn) -> str:
    """Build a plain-text summary of a customer and their return history."""
    row = fetch_one(conn,
        "SELECT * FROM retail_customers WHERE customer_id = :1", [customer_id])
    if not row:
        return ""

    returns = fetch_one(conn, """
        SELECT COUNT(*) AS total_returns,
               SUM(CASE WHEN status='APPROVED' THEN 1 ELSE 0 END) AS approved,
               SUM(CASE WHEN status='DENIED'   THEN 1 ELSE 0 END) AS denied,
               SUM(CASE WHEN status='PENDING'  THEN 1 ELSE 0 END) AS pending
        FROM return_requests WHERE customer_id = :1
    """, [customer_id])

    return (
        f"Customer #{customer_id} Profile:\n"
        f"  Name: {row['name']}\n"
        f"  Loyalty Tier: {row['loyalty_tier']}\n"
        f"  Risk Score: {row['risk_score']} (0=low risk, 1=high risk)\n"
        f"  Total Purchases: ${row['total_purchases']}\n"
        f"  Return Count: {row['return_count']}\n"
        f"  Return History: {returns['total_returns']} total, "
        f"{returns['approved']} approved, {returns['denied']} denied, "
        f"{returns['pending']} pending\n"
    )


def rag_pipeline(query: str, context_text: str, return_id: int, conn) -> str:
    """
    Full 8-step RAG pipeline — mirrors Oracle Retail workshop flow.

    Step 1:  Receive query + context text (recommendation / policy text)
    Step 2:  Chunk the context text
    Step 3:  Generate embeddings for each chunk
    Step 4:  Store embeddings in Oracle return_chunks table (only for valid return IDs)
    Step 5:  Perform Oracle Vector Search (VECTOR_DISTANCE COSINE)
    Step 6:  Retrieve top-k relevant chunks
    Step 7:  Build augmented prompt with retrieved context
    Step 8:  Send to GPT-3.5-turbo, return final answer
    """
    # Steps 2-4: only store chunks when we have a real return_id
    if context_text and return_id > 0:
        try:
            store_chunks(return_id, context_text, conn)
            logger.info("RAG: stored chunks for return_id=%d", return_id)
        except Exception as e:
            logger.warning("RAG: could not store chunks: %s", e)

    # Steps 5-6: Oracle Vector Search
    similar = search_similar(query, conn=conn)

    # Step 7: Build context — direct DB context first, then vector search results
    context_parts = []
    if context_text:
        context_parts.append(context_text)
    for result in similar:
        context_parts.append(
            f"[Policy chunk | similarity={1 - result.distance:.2f}]\n"
            f"{result.chunk_text}"
        )
    context = "\n\n".join(context_parts)

    # Step 8: Generate answer via OpenAI
    return chat_completion(query, context)


def ask_ai_guru(question: str, return_id: int | None, conn) -> str:
    """
    AI Guru chatbot entry point.
    Detects return IDs or customer IDs from the question, fetches DB context, then runs RAG.
    """
    context_text = ""

    resolved_return_id = return_id or _extract_return_id(question)
    if resolved_return_id:
        context_text = _fetch_return_context(resolved_return_id, conn)
    else:
        customer_id = _extract_customer_id(question)
        if customer_id:
            context_text = _fetch_customer_context(customer_id, conn)

    return rag_pipeline(question, context_text, resolved_return_id or 0, conn)
