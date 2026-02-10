"""Task model for todo items with user ownership enforcement."""

from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional
from app.models import TaskStatus


class Task(SQLModel, table=True):
    """Task entity with user ownership enforcement.

    All operations on tasks must validate ownership via the user_id foreign key.
    """
    __tablename__ = "tasks"

    # Primary key
    id: Optional[int] = Field(default=None, primary_key=True)

    # Foreign key to user (references Better Auth user table)
    user_id: str = Field(
        index=True,  # Index for efficient filtering
        nullable=False,
        description="ID of the user who owns this task"
    )

    # Task fields
    title: str = Field(
        max_length=200,
        nullable=False,
        description="Task title (required, max 200 characters)"
    )

    description: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Optional task description (max 2000 characters)"
    )

    status: TaskStatus = Field(
        default=TaskStatus.PENDING,
        description="Task status: pending, in_progress, or completed"
    )

    is_completed: bool = Field(
        default=False,
        index=True,  # Index for filtering completed/incomplete tasks
        description="Boolean flag for quick completion filtering"
    )

    due_date: Optional[datetime] = Field(
        default=None,
        description="Optional due date for the task"
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when task was created"
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when task was last updated"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "id": 123,
                "user_id": "user-abc-123",
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "status": "pending",
                "is_completed": False,
                "due_date": "2026-02-10T12:00:00Z",
                "created_at": "2026-02-08T10:00:00Z",
                "updated_at": "2026-02-08T10:00:00Z"
            }
        }
