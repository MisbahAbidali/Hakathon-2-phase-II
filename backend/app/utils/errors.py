"""Custom exception classes for the application."""

from fastapi import HTTPException, status


class UnauthorizedError(HTTPException):
    """Raised when authentication fails or token is invalid."""
    def __init__(self, detail: str = "Unauthorized"):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


class ForbiddenError(HTTPException):
    """Raised when authenticated user lacks permission for the resource."""
    def __init__(self, detail: str = "Forbidden: cannot access other user's data"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class NotFoundError(HTTPException):
    """Raised when requested resource doesn't exist or doesn't belong to user."""
    def __init__(self, detail: str = "Task not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
