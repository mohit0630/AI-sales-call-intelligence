from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class RepPerformance(BaseModel):
    listening_score: int
    empathy_score: int
    product_knowledge: int
    closing_attempt: bool


class CallInsights(BaseModel):
    language: str
    sentiment: str
    sentiment_score: int
    call_summary: str
    objections: List[str]
    buying_signals: List[str]
    sales_score: int
    rep_performance: RepPerformance
    suggestions: List[str]
    call_outcome: str


class CallRecord(BaseModel):
    id: Optional[int] = None
    filename: str
    transcript: str
    insights: CallInsights
    created_at: Optional[str] = None