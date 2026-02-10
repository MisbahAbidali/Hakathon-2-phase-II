"""Pydantic schemas for Task API requests and responses."""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from app.models import TaskStatus


class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title (required)")
    description: Optional[str] = Field(None, max_length=2000, description="Optional task description")
    status: Optional[TaskStatus] = Field(TaskStatus.PENDING, description="Initial status (default: pending)")
    due_date: Optional[datetime] = Field(None, description="Optional due date")

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        """Ensure title is not just whitespace."""
        if not v or not v.strip():
            raise ValueError('Title cannot be empty')
        return v.strip()

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "status": "pending",
                "due_date": "2026-02-10T12:00:00Z"
            }
        }


class TaskUpdate(BaseModel):
    """Schema for updating an existing task (all fields optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[TaskStatus] = None
    is_completed: Optional[bool] = None
    due_date: Optional[datetime] = None

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v: Optional[str]) -> Optional[str]:
        """Ensure title is not just whitespace if provided."""
        if v is not None and (not v or not v.strip()):
            raise ValueError('Title cannot be empty')
        return v.strip() if v else v

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries (updated)",
                "status": "completed",
                "is_completed": True
            }
        }


class TaskResponse(BaseModel):
    """Schema for task responses (includes all fields)."""
    id: int
    user_id: str
    title: str
    description: Optional[str]
    status: TaskStatus
    is_completed: bool
    due_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # Enable ORM mode for SQLModel compatibility
        json_schema_extra = {
            "example": {
                "id": 123,
                "user_id": "user-abc-123",
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "status": "completed",
                "is_completed": True,
                "due_date": "2026-02-10T12:00:00Z",
                "created_at": "2026-02-08T10:00:00Z",
                "updated_at": "2026-02-08T15:30:00Z"
            }
        }
