# Data Model: Task API with JWT Authentication

**Feature**: Task API with JWT Authentication
**Date**: 2026-02-08
**Database**: Neon Serverless PostgreSQL

## Entity Definitions

### Task

Represents a todo item owned by a single user. All operations must validate ownership via `user_id`.

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | Primary key, auto-increment | Unique task identifier |
| `user_id` | String | NOT NULL, indexed | Owner of the task (from JWT token) |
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

**Validation Rules**:
1. `title` must not be empty string
2. `title` length must not exceed 200 characters
3. `description` length must not exceed 2000 characters if provided
4. `status` must be one of: pending, in_progress, completed
5. `user_id` must match authenticated user's ID from JWT token
6. `updated_at` must be updated on every modification

### TaskStatus Enum

```
PENDING = "pending"
IN_PROGRESS = "in_progress"
COMPLETED = "completed"
```

**State Transitions**: No validation enforced - any status can transition to any other status.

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

    CONSTRAINT tasks_status_check CHECK (status IN ('pending', 'in_progress', 'completed'))
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_is_completed ON tasks(is_completed);
```

---

## Relationships

### Task → User (Many-to-One)

- Each task belongs to exactly one user (via `user_id`)
- A user can have zero or many tasks
- Relationship enforced at application level (database queries filter by user_id)
- No foreign key constraint to external user table (Better Auth manages users separately)

---

## Pydantic Schemas

### TaskCreate (Request)

```python
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[TaskStatus] = Field(TaskStatus.PENDING)
    due_date: Optional[datetime] = None
```

### TaskUpdate (Request)

```python
class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[TaskStatus] = None
    is_completed: Optional[bool] = None
    due_date: Optional[datetime] = None
```

### TaskResponse (Response)

```python
class TaskResponse(BaseModel):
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
        from_attributes = True
```

---

## Synchronization Rules

### Status ↔ is_completed Sync

When updating a task:
- If `status` changes to `COMPLETED` → set `is_completed = True`
- If `status` changes away from `COMPLETED` → set `is_completed = False`
- If `is_completed` set to `True` → set `status = COMPLETED`
- If `is_completed` set to `False` and status was `COMPLETED` → set `status = PENDING`
