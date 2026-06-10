"""
FastMCP server — exposes RetailReturnAI tools to any MCP-compatible client.
Run: python -m backend.mcp.server
"""
from fastmcp import FastMCP
from backend.app.db import get_connection
from backend.app import services
from backend.app.recommendation_service import generate_recommendation
from backend.app.rag_service import ask_ai_guru
from backend.app.vector_service import search_similar

mcp = FastMCP("RetailReturnAI")


@mcp.tool()
def get_customer(customer_id: int) -> dict:
    """Get customer profile by ID."""
    conn = get_connection()
    try:
        return services.get_customer(customer_id, conn).model_dump()
    finally:
        conn.close()


@mcp.tool()
def get_return_request(return_id: int) -> dict:
    """Get a return request by ID."""
    conn = get_connection()
    try:
        return services.get_return_request(return_id, conn).model_dump()
    finally:
        conn.close()


@mcp.tool()
def get_customer_history(customer_id: int) -> list[dict]:
    """Get all return requests for a customer."""
    conn = get_connection()
    try:
        return [r.model_dump() for r in services.get_customer_history(customer_id, conn)]
    finally:
        conn.close()


@mcp.tool()
def generate_ai_recommendation(return_id: int) -> dict:
    """Run AI recommendation engine on a return request."""
    conn = get_connection()
    try:
        return generate_recommendation(return_id, conn).model_dump()
    finally:
        conn.close()


@mcp.tool()
def ask_guru(question: str, return_id: int = 0) -> str:
    """Ask AI Guru a question using RAG + Oracle Vector Search."""
    conn = get_connection()
    try:
        return ask_ai_guru(question, return_id if return_id > 0 else None, conn)
    finally:
        conn.close()


@mcp.tool()
def search_similar_returns(query: str, top_k: int = 3) -> list[dict]:
    """Vector-search return chunks similar to the query."""
    conn = get_connection()
    try:
        return [r.model_dump() for r in search_similar(query, top_k=top_k, conn=conn)]
    finally:
        conn.close()


@mcp.tool()
def get_policy_rules(category: str) -> list[dict]:
    """Get return policies for a product category."""
    conn = get_connection()
    try:
        return [p.model_dump() for p in services.get_policy_rules(category, conn)]
    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run()
