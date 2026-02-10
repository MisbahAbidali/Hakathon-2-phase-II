"""Database models package.

Exports all models and enums for easy importing.
"""

from enum import Enum


class TaskStatus(str, Enum):
    """Valid task status values."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
