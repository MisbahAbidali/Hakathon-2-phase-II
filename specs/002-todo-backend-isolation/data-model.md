# Data Model: Core Todo Backend with User Isolation

**Feature**: Core Todo Backend with User Isolation
**Date**: 2026-02-08
**Database**: Neon Serverless PostgreSQL

## Entity Definitions

### Task

Represents a todo item owned by a single user. All operations on tasks must validate ownership via the `user_id` foreign key.

**SQLModel Definition**:
```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum

class TaskStatus(str, Enum):
    """Valid task status values"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class Task(SQLModel, table=True):
    """Task entity with user ownership enforcement"""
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
```

**Field Specifications**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | Primary key, auto-increment | Unique task identifier |
| `user_id` | String | NOT NULL, indexed, foreign key | Owner of the task (from JWT token) |
| `title` | String | NOT NULL, max 200 chars | Task title (required) |
| `description` | String | Nullable, max 2000 chars | Optional task description |
| `status` | Enum | NOT NULL, default 'pending' | One of: pending, in_progress, completed |
| `is_completed` | Boolean | NOT NULL, indexed, default False | Quick completion flag |
| `due_date` | DateTime | Nullable | Optional due date (ISO 8601 format) |
| `created_at` | DateTime | NOT NULL, default UTC now | Creation timestamp |
| `updated_at` | DateTime | NOT NULL, default UTC now | Last modification timestamp |

**Indexes**:
- Primary key on `id` (automatic)
- Index on `user_id` for efficient user-specific queries
- Index on `is_completed` for filtering completed/incomplete tasks
- Composite index on `(user_id, created_at)` for sorted task lists (optional optimization)

**Validation Rules**:
1. `title` must not be empty string (enforced by Pydantic schema)
2. `title` length must not exceed 200 characters
3. `description` length must not exceed 2000 characters if provided
4. `status` must be one of the enum values (pending, in_progress, completed)
5. `user_id` must match the authenticated user's ID from JWT token
6. `due_date` must be valid ISO 8601 datetime if provided
7. `updated_at` must be updated on every modification (handled by application logic)

**State Transitions**:

```
pending ──────────> in_progress ──────────> completed
   │                     │                       │
   │                     │                       │
   └─────────────────────┴───────────────────────┘
           (any status can transition to any other status)
```

**Note**: No validation enforced on status transitions. Users can move tasks directly from pending to completed without going through in_progress (per spec assumption AS-010).

---

## Database Schema

### Table: `tasks`

```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    title VARCHAR(200) NOT NULL,
    description VARCHAR(2000),
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    due_date TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Indexes for query optimization
    CONSTRAINT tasks_status_check CHECK (status IN ('pending', 'in_progress', 'completed'))
);

-- Index for user-specific queries (critical for performance)
CREATE INDEX idx_tasks_user_id ON tasks(user_id);

-- Index for filtering by completion status
CREATE INDEX idx_tasks_is_completed ON tasks(is_completed);

-- Optional: Composite index for sorted user task lists
CREATE INDEX idx_tasks_user_created ON tasks(user_id, created_at DESC);
```

**Note**: Foreign key constraint to Better Auth `users` table is not defined in this feature's scope. User management is handled separately by Better Auth. The `user_id` column stores the user identifier from JWT tokens.

---

## Relationships

### Task → User (Many-to-One)

- Each task belongs to exactly one user (via `user_id` foreign key)
- A user can have zero or many tasks
- Relationship is enforced at application level (database queries filter by user_id)
- Cascade behavior: If user deletion is implemented in future, tasks should be cascade deleted (hard delete) as per spec edge case resolution

**Application-Level Enforcement**:
```python
# Always filter by authenticated user ID
tasks = db.query(Task).filter(Task.user_id == authenticated_user_id).all()

# Never allow cross-user access
if task.user_id != authenticated_user_id:
    raise HTTPException(status_code=403, detail="Forbidden")
```

---

## Pydantic Schemas (API Contracts)

### TaskCreate (Request)

Used for creating new tasks via POST endpoint.

```python
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime

class TaskCreate(BaseModel):
    """Schema for creating a new task"""
    title: str = Field(..., min_length=1, max_length=200, description="Task title (required)")
    description: Optional[str] = Field(None, max_length=2000, description="Optional task description")
    status: Optional[TaskStatus] = Field(TaskStatus.PENDING, description="Initial status (default: pending)")
    due_date: Optional[datetime] = Field(None, description="Optional due date")

    @validator('title')
    def title_not_empty(cls, v):
        """Ensure title is not just whitespace"""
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
```

### TaskUpdate (Request)

Used for updating existing tasks via PUT endpoint. All fields optional to allow partial updates.

```python
class TaskUpdate(BaseModel):
    """Schema for updating an existing task (all fields optional)"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[TaskStatus] = None
    is_completed: Optional[bool] = None
    due_date: Optional[datetime] = None

    @validator('title')
    def title_not_empty(cls, v):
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
```

### TaskResponse (Response)

Used for returning task data in API responses.

```python
class TaskResponse(BaseModel):
    """Schema for task responses (includes all fields)"""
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
```

---

## Migration Strategy

**Initial Migration** (Create tasks table):

Using Alembic (optional for hackathon, but recommended for production):

```python
"""create tasks table

Revision ID: 001
Revises:
Create Date: 2026-02-08 10:00:00
"""

from alembic import op
import sqlalchemy as sa

def upgrade():
    op.create_table(
        'tasks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.String(length=2000), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('is_completed', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_tasks_user_id', 'tasks', ['user_id'])
    op.create_index('idx_tasks_is_completed', 'tasks', ['is_completed'])
    op.create_index('idx_tasks_user_created', 'tasks', ['user_id', 'created_at'], postgresql_ops={'created_at': 'DESC'})

def downgrade():
    op.drop_index('idx_tasks_user_created', table_name='tasks')
    op.drop_index('idx_tasks_is_completed', table_name='tasks')
    op.drop_index('idx_tasks_user_id', table_name='tasks')
    op.drop_table('tasks')
```

**Alternative** (For hackathon simplicity):

Use SQLModel's `create_all()` for automatic table creation:

```python
# database.py
from sqlmodel import create_engine, SQLModel
from models.task import Task  # Import all models

engine = create_engine(DATABASE_URL)

def init_db():
    """Create all tables if they don't exist"""
    SQLModel.metadata.create_all(engine)
```

Call `init_db()` on application startup in `main.py`.

---

## Data Access Patterns

### Security-Critical Pattern: Always Filter by User ID

**MANDATORY**: Every query MUST include `WHERE user_id = {authenticated_user_id}` filter.

```python
# ✅ CORRECT: Filter by user_id
task = db.query(Task).filter(
    Task.id == task_id,
    Task.user_id == authenticated_user_id
).first()

# ❌ WRONG: Missing user_id filter (security vulnerability!)
task = db.query(Task).filter(Task.id == task_id).first()
```

### Common Query Patterns

**List all tasks for user**:
```python
tasks = db.query(Task).filter(Task.user_id == user_id).order_by(Task.created_at.desc()).all()
```

**Get single task (with ownership verification)**:
```python
task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
if not task:
    raise HTTPException(status_code=404, detail="Task not found")
```

**Create task**:
```python
task = Task(
    user_id=authenticated_user_id,
    title=task_create.title,
    description=task_create.description,
    status=task_create.status
)
db.add(task)
db.commit()
db.refresh(task)
return task
```

**Update task**:
```python
task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
if not task:
    raise HTTPException(status_code=404, detail="Task not found")

# Update fields
if task_update.title is not None:
    task.title = task_update.title
if task_update.status is not None:
    task.status = task_update.status
    task.is_completed = (task_update.status == TaskStatus.COMPLETED)

task.updated_at = datetime.utcnow()
db.commit()
db.refresh(task)
return task
```

**Delete task**:
```python
task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
if not task:
    raise HTTPException(status_code=404, detail="Task not found")

db.delete(task)
db.commit()
```

---

## Performance Considerations

1. **Indexes**: The `idx_tasks_user_id` index is critical for query performance. Without it, user-specific queries would require full table scans.

2. **Query Optimization**: For large task lists (>1000 tasks), implement pagination:
   ```python
   tasks = db.query(Task).filter(Task.user_id == user_id).offset(skip).limit(limit).all()
   ```

3. **Timestamps**: Use database server time (`CURRENT_TIMESTAMP`) for consistency across timezones. Application-level timestamps are acceptable for hackathon simplicity.

4. **Connection Pooling**: Use `NullPool` for serverless environments to avoid stale connections. See `research.md` for details.

---

## Summary

- **Single entity**: Task with user ownership via `user_id` foreign key
- **Security**: All queries MUST filter by authenticated user's ID
- **Validation**: Pydantic schemas enforce field constraints at API boundary
- **Indexes**: Optimize for user-specific queries and completion filtering
- **State management**: No enforced status transition validation (flexible workflow)
- **Migration**: Use Alembic for production or SQLModel's `create_all()` for simplicity

**Ready for contract generation (Phase 1: OpenAPI schema)**.
