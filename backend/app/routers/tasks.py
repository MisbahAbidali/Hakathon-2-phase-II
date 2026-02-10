"""Task CRUD endpoints with JWT authentication and user isolation."""

from fastapi import APIRouter, Depends, status
from sqlmodel import Session, select
from datetime import datetime
from typing import List
from app.database import get_db
from app.auth.dependencies import get_current_user_id
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.utils.errors import ForbiddenError, NotFoundError


router = APIRouter(prefix="/api/users", tags=["Tasks"])


@router.post("/{user_id}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    user_id: str,
    task_create: TaskCreate,
    authenticated_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Create a new task for the authenticated user.

    Args:
        user_id: User ID from URL path.
        task_create: Task creation data.
        authenticated_user_id: User ID from JWT token.
        db: Database session.

    Returns:
        TaskResponse: Created task with all fields.

    Raises:
        ForbiddenError: If URL user_id doesn't match JWT user_id.
    """
    # Validate URL user_id matches JWT user_id
    if user_id != authenticated_user_id:
        raise ForbiddenError()

    # Create task
    task = Task(
        user_id=authenticated_user_id,
        title=task_create.title,
        description=task_create.description,
        status=task_create.status,
        is_completed=(task_create.status == "completed"),
        due_date=task_create.due_date
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@router.get("/{user_id}/tasks", response_model=List[TaskResponse])
async def list_tasks(
    user_id: str,
    authenticated_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """List all tasks for the authenticated user.

    Args:
        user_id: User ID from URL path.
        authenticated_user_id: User ID from JWT token.
        db: Database session.

    Returns:
        List[TaskResponse]: List of user's tasks.

    Raises:
        ForbiddenError: If URL user_id doesn't match JWT user_id.
    """
    # Validate URL user_id matches JWT user_id
    if user_id != authenticated_user_id:
        raise ForbiddenError()

    # Query tasks filtered by user_id
    statement = select(Task).where(Task.user_id == authenticated_user_id)
    tasks = db.exec(statement).all()

    return tasks


@router.get("/{user_id}/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    user_id: str,
    task_id: int,
    authenticated_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get a single task by ID for the authenticated user.

    Args:
        user_id: User ID from URL path.
        task_id: Task ID to retrieve.
        authenticated_user_id: User ID from JWT token.
        db: Database session.

    Returns:
        TaskResponse: Task details.

    Raises:
        ForbiddenError: If URL user_id doesn't match JWT user_id.
        NotFoundError: If task doesn't exist or doesn't belong to user.
    """
    # Validate URL user_id matches JWT user_id
    if user_id != authenticated_user_id:
        raise ForbiddenError()

    # Query task by ID AND user_id (ownership verification)
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == authenticated_user_id
    )
    task = db.exec(statement).first()

    if not task:
        # Return 404 without revealing whether task exists for another user
        raise NotFoundError()

    return task


@router.put("/{user_id}/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    user_id: str,
    task_id: int,
    task_update: TaskUpdate,
    authenticated_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update an existing task for the authenticated user.

    Args:
        user_id: User ID from URL path.
        task_id: Task ID to update.
        task_update: Task update data.
        authenticated_user_id: User ID from JWT token.
        db: Database session.

    Returns:
        TaskResponse: Updated task details.

    Raises:
        ForbiddenError: If URL user_id doesn't match JWT user_id.
        NotFoundError: If task doesn't exist or doesn't belong to user.
    """
    # Validate URL user_id matches JWT user_id
    if user_id != authenticated_user_id:
        raise ForbiddenError()

    # Query task by ID AND user_id (ownership verification)
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == authenticated_user_id
    )
    task = db.exec(statement).first()

    if not task:
        raise NotFoundError()

    # Update fields if provided
    if task_update.title is not None:
        task.title = task_update.title
    if task_update.description is not None:
        task.description = task_update.description
    if task_update.status is not None:
        task.status = task_update.status
        # Sync is_completed with status
        task.is_completed = (task_update.status.value == "completed")
    if task_update.is_completed is not None:
        task.is_completed = task_update.is_completed
        # Sync status with is_completed
        if task_update.is_completed:
            task.status = "completed"
        elif task.status.value == "completed":
            task.status = "pending"
    if task_update.due_date is not None:
        task.due_date = task_update.due_date

    # Update timestamp
    task.updated_at = datetime.utcnow()

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@router.patch("/{user_id}/tasks/{task_id}/complete", response_model=TaskResponse)
async def toggle_complete(
    user_id: str,
    task_id: int,
    authenticated_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Toggle task completion status.

    Args:
        user_id: User ID from URL path.
        task_id: Task ID to toggle.
        authenticated_user_id: User ID from JWT token.
        db: Database session.

    Returns:
        TaskResponse: Updated task details.

    Raises:
        ForbiddenError: If URL user_id doesn't match JWT user_id.
        NotFoundError: If task doesn't exist or doesn't belong to user.
    """
    # Validate URL user_id matches JWT user_id
    if user_id != authenticated_user_id:
        raise ForbiddenError()

    # Query task by ID AND user_id (ownership verification)
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == authenticated_user_id
    )
    task = db.exec(statement).first()

    if not task:
        raise NotFoundError()

    # Toggle completion
    task.is_completed = not task.is_completed
    task.status = "completed" if task.is_completed else "pending"
    task.updated_at = datetime.utcnow()

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@router.delete("/{user_id}/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    user_id: str,
    task_id: int,
    authenticated_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Delete a task for the authenticated user.

    Args:
        user_id: User ID from URL path.
        task_id: Task ID to delete.
        authenticated_user_id: User ID from JWT token.
        db: Database session.

    Returns:
        None (204 No Content on success).

    Raises:
        ForbiddenError: If URL user_id doesn't match JWT user_id.
        NotFoundError: If task doesn't exist or doesn't belong to user.
    """
    # Validate URL user_id matches JWT user_id
    if user_id != authenticated_user_id:
        raise ForbiddenError()

    # Query task by ID AND user_id (ownership verification)
    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == authenticated_user_id
    )
    task = db.exec(statement).first()

    if not task:
        raise NotFoundError()

    # Delete task
    db.delete(task)
    db.commit()

    return None
