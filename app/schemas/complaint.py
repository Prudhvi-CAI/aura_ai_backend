from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

Language = Literal["en", "es", "fr", "de", "hi", "ar"]
Priority = Literal["critical", "high", "medium", "low"]
Sentiment = Literal["negative", "neutral", "positive"]
Status = Literal["open", "in_progress", "resolved", "escalated"]


class ComplaintAnalyzeRequest(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=200)]
    description: Annotated[str, Field(min_length=1, max_length=8000)]
    language: Language = "en"
    category: Annotated[str | None, Field(default=None, max_length=50)] = None


class ComplaintAnalyzeResponse(BaseModel):
    category: str
    priority: Priority
    sentiment: Sentiment
    confidence: int
    summary: str
    smart_response: str


class ComplaintRecord(BaseModel):
    id: str
    title: str
    description: str
    category: str
    priority: Priority
    sentiment: Sentiment
    confidence: int
    summary: str
    smart_response: str
    status: Status
    language: Language
    created_at: datetime
    updated_at: datetime


class ComplaintCreateResult(BaseModel):
    message: str
    data: ComplaintRecord
