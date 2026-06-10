import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.app.db import get_connection
from backend.app.models import (
    ReturnRequestCreate, ChatMessage, ChatResponse, VectorSearchResult
)
from backend.app import services
from backend.app.recommendation_service import generate_recommendation
from backend.app.rag_service import ask_ai_guru
from backend.app.vector_service import search_similar

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Retail Return Authorization API",
    version="1.0.0",
    description="AI-powered retail return decisions using Oracle Vector Search + GPT-3.5-turbo"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "RetailReturnAI"}


# ── Customers ────────────────────────────────────────────────

@app.get("/customer/{customer_id}")
def get_customer(customer_id: int):
    conn = get_connection()
    try:
        return services.get_customer(customer_id, conn)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    finally:
        conn.close()


@app.get("/customer/{customer_id}/history")
def get_customer_history(customer_id: int):
    conn = get_connection()
    try:
        return services.get_customer_history(customer_id, conn)
    finally:
        conn.close()


# ── Return Requests ──────────────────────────────────────────

@app.get("/returns")
def list_returns():
    conn = get_connection()
    try:
        return services.get_all_returns(conn)
    finally:
        conn.close()


@app.get("/returns/{return_id}")
def get_return(return_id: int):
    conn = get_connection()
    try:
        return services.get_return_request(return_id, conn)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    finally:
        conn.close()


@app.post("/returns", status_code=201)
def create_return(data: ReturnRequestCreate):
    conn = get_connection()
    try:
        return services.create_return_request(data, conn)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


# ── AI Recommendation ────────────────────────────────────────

@app.post("/recommendation/{return_id}")
def recommendation(return_id: int):
    conn = get_connection()
    try:
        return generate_recommendation(return_id, conn)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("recommendation error: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


# ── AI Guru Chat ─────────────────────────────────────────────

@app.post("/chat", response_model=ChatResponse)
def chat(msg: ChatMessage):
    conn = get_connection()
    try:
        answer = ask_ai_guru(msg.question, msg.return_id, conn)
        return ChatResponse(answer=answer)
    except Exception as e:
        logger.error("chat error: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


# ── Vector Search ────────────────────────────────────────────

@app.post("/search")
def vector_search(body: dict):
    query = body.get("query", "")
    top_k = body.get("top_k", 3)
    if not query:
        raise HTTPException(status_code=400, detail="query is required")
    conn = get_connection()
    try:
        return search_similar(query, top_k=top_k, conn=conn)
    finally:
        conn.close()


# ── Policies ─────────────────────────────────────────────────

@app.get("/policies")
def get_policies(category: str = None):
    conn = get_connection()
    try:
        return services.get_policy_rules(category or "Electronics", conn)
    finally:
        conn.close()


# ── Dashboard Stats ──────────────────────────────────────────

@app.get("/stats")
def get_stats():
    conn = get_connection()
    try:
        return services.get_stats(conn)
    finally:
        conn.close()
