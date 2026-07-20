from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Priority = Literal["critical", "high", "medium", "low"]
Sentiment = Literal["negative", "neutral", "positive"]
Status = Literal["open", "in_progress", "resolved", "escalated"]


class ComplaintDocument(BaseModel):
    id: str = Field(default_factory=lambda: "")
    title: str
    description: str
    category: str
    priority: Priority
    sentiment: Sentiment
    confidence: int
    summary: str
    smart_response: str
    status: Status = "open"
    language: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
