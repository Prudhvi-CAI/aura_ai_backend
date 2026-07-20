from typing import Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    success: bool = False
    error: str = Field(...)
    details: dict[str, Any] | None = None


class SuccessResponse(BaseModel):
    success: bool = True
    data: Any
