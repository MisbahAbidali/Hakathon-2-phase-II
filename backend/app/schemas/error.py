"""Pydantic schema for error responses."""

from pydantic import BaseModel, Field
from typing import Dict, Any, Optional


class ErrorResponse(BaseModel):
    """Standard error response schema."""
    error: str = Field(..., description="Error type or code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Optional additional error context")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Unauthorized",
                "message": "Invalid token",
                "details": {}
            }
        }
