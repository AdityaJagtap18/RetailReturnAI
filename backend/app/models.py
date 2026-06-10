from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


class Customer(BaseModel):
    customer_id: int
    name: str
    email: str
    phone: Optional[str] = None
    loyalty_tier: str
    total_purchases: float
    return_count: int
    risk_score: float
    created_at: Optional[datetime] = None


class Product(BaseModel):
    product_id: int
    name: str
    category: str
    brand: Optional[str] = None
    price: float
    return_policy_days: int
    is_returnable: int


class ReturnPolicy(BaseModel):
    policy_id: int
    policy_name: str
    category: Optional[str] = None
    max_days: int
    condition_required: str
    policy_text: str


class ReturnReason(BaseModel):
    reason_id: int
    reason_code: str
    reason_description: str
    auto_approve_eligible: int


class ReturnRequest(BaseModel):
    return_id: int
    customer_id: int
    product_id: int
    reason_id: int
    purchase_date: Optional[datetime] = None
    return_requested_date: Optional[datetime] = None
    item_condition: str
    status: str
    ai_recommendation: Optional[str] = None
    risk_score: Optional[float] = None
    confidence_score: Optional[float] = None
    ai_explanation: Optional[str] = None
    next_actions: Optional[str] = None


class ReturnRequestCreate(BaseModel):
    customer_id: int
    product_id: int
    reason_id: int
    purchase_date: datetime
    item_condition: str = "GOOD"


class AIRecommendation(BaseModel):
    decision: str                  # APPROVE | DENY | REQUEST_INFO
    risk_score: float
    confidence_score: float
    explanation: str
    next_actions: List[str]


class ChatMessage(BaseModel):
    question: str
    return_id: Optional[int] = None


class ChatResponse(BaseModel):
    answer: str
    sources: Optional[List[str]] = None


class VectorSearchResult(BaseModel):
    chunk_id: int
    return_id: int
    chunk_text: str
    distance: float
