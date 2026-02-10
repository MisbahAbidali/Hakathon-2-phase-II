# Data Model: Todo Full-Stack Web Application

**Feature**: 001-todo-fullstack-web
**Created**: 2026-02-07
**Purpose**: Define database schema, entity relationships, and validation rules

## Entity Relationship Diagram

```
┌─────────────────────────────┐
│          User               │
├─────────────────────────────┤
│ PK  id: int                 │
│ UQ  email: string(255)      │
│     hashed_password: string │
│     created_at: datetime    │
└─────────────────────────────┘
              │
              │ 1:N (owns)
              │
              ▼
┌─────────────────────────────┐
│          Todo               │
├─────────────────────────────┤
│ PK  id: int                 │
│     title: string(200)      │
│     description: string?    │
│     status: enum            │
│ FK  user_id: int            │
│     created_at: datetime    │
│     updated_at: datetime    │
└─────────────────────────────┘
```

**Relationship**: One User owns Many Todos (1:N)
- A user can have zero or more todos
- Each todo belongs to exactly one user
- Cascade delete: When a user is deleted, all their todos are deleted (future feature)

---

## Entities

### User

**Purpose**: Represents a registered user account with authentication credentials.

**Table Name**: `users`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique user identifier |
| `email` | VARCHAR(255) | UNIQUE, NOT NULL, INDEX | User's email address (login identifier) |
| `hashed_password` | VARCHAR(255) | NOT NULL | Bcrypt-hashed password |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | Account creation timestamp (UTC) |

**Indexes**:
- Primary key on `id` (automatic)
- Unique index on `email` (for fast lookup during signin)

**Validation Rules** (enforced at application layer):
- **Email** (FR-002):
  - Must match email format: `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`
  - Max length: 255 characters
  - Case-insensitive uniqueness (lowercase before storage)

- **Password** (FR-003, before hashing):
  - Minimum 8 characters
  - At least 1 uppercase letter
  - At least 1 lowercase letter
  - At least 1 number
  - Regex: `^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$`

- **Hashed Password** (FR-004):
  - Stored using bcrypt algorithm
  - Never exposed in API responses
  - Cost factor: 12 (balance security and performance)

**State Transitions**: None (user accounts are always active in v1)

**Example**:
```json
{
  "id": 1,
  "email": "user@example.com",
  "hashed_password": "$2b$12$KIXxPz...",
  "created_at": "2026-02-07T10:30:00Z"
}
```

---

### Todo

**Purpose**: Represents a task item owned by a user.

**Table Name**: `todos`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique todo identifier |
| `title` | VARCHAR(200) | NOT NULL | Todo title/summary |
| `description` | VARCHAR(1000) | NULL | Optional detailed description |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'pending', CHECK IN ('pending', 'complete') | Todo completion status |
| `user_id` | INTEGER | FOREIGN KEY (users.id), NOT NULL, INDEX | Owner's user ID |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | Todo creation timestamp (UTC) |
| `updated_at` | TIMESTAMP | NOT NULL, DEFAULT NOW(), ON UPDATE NOW() | Last modification timestamp (UTC) |

**Indexes**:
- Primary key on `id` (automatic)
- Foreign key index on `user_id` (for fast user-specific queries)

**Foreign Keys**:
- `user_id` REFERENCES `users(id)` ON DELETE CASCADE (future feature)

**Validation Rules** (enforced at application layer):
- **Title** (FR-027):
  - Required (cannot be empty string)
  - Max length: 200 characters
  - Min length: 1 character
  - Trimmed (leading/trailing whitespace removed)

- **Description** (FR-028):
  - Optional (can be NULL or empty string)
  - Max length: 1000 characters
  - Trimmed if provided

- **Status** (FR-017):
  - Enum: `"pending"` or `"complete"`
  - Default: `"pending"` on creation
  - Case-sensitive

- **User ID** (FR-015, FR-019):
  - Must reference an existing user
  - Automatically set from authenticated user's JWT token
  - Never modifiable after creation (ownership cannot change)

**State Transitions** (FR-021):
```
pending ←→ complete
```
- Todos can toggle between pending and complete
- No other status values allowed
- Transition triggered by user action (checkbox/button)

**Example**:
```json
{
  "id": 42,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and coffee",
  "status": "pending",
  "user_id": 1,
  "created_at": "2026-02-07T10:35:00Z",
  "updated_at": "2026-02-07T10:35:00Z"
}
```

---

## SQLModel Schemas

### User Model (Python)

```python
from sqlmodel import Field, SQLModel, Relationship
from datetime import datetime
from typing import Optional

class User(SQLModel, table=True):
    """
    User entity representing a registered account.

    Relationships:
        - owns many todos (1:N)
    """
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(
        unique=True,
        index=True,
        max_length=255,
        sa_column_kwargs={"nullable": False}
    )
    hashed_password: str = Field(
        max_length=255,
        sa_column_kwargs={"nullable": False}
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"nullable": False}
    )

    # Relationships (ORM only, not in DB)
    todos: list["Todo"] = Relationship(
        back_populates="owner",
        cascade_delete=True  # Future feature: delete todos when user deleted
    )

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "hashed_password": "$2b$12$...",
                "created_at": "2026-02-07T10:30:00Z"
            }
        }
```

### Todo Model (Python)

```python
from sqlmodel import Field, SQLModel, Relationship
from datetime import datetime
from typing import Optional
from enum import Enum

class TodoStatus(str, Enum):
    """Enumeration of valid todo statuses."""
    PENDING = "pending"
    COMPLETE = "complete"

class Todo(SQLModel, table=True):
    """
    Todo entity representing a task owned by a user.

    Relationships:
        - belongs to one user (N:1)

    Ownership Enforcement (FR-019, FR-024, FR-025):
        - All queries MUST filter by user_id
        - Attempting to access another user's todo returns 403 Forbidden
    """
    __tablename__ = "todos"

    id: Optional[int] = Field(default=None, primary_key=True)

    title: str = Field(
        max_length=200,
        min_length=1,
        sa_column_kwargs={"nullable": False}
    )

    description: Optional[str] = Field(
        default=None,
        max_length=1000,
        sa_column_kwargs={"nullable": True}
    )

    status: TodoStatus = Field(
        default=TodoStatus.PENDING,
        sa_column_kwargs={"nullable": False}
    )

    user_id: int = Field(
        foreign_key="users.id",
        index=True,  # Critical for performance on user-specific queries
        sa_column_kwargs={"nullable": False}
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"nullable": False}
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={
            "nullable": False,
            "onupdate": datetime.utcnow
        }
    )

    # Relationships (ORM only, not in DB)
    owner: Optional[User] = Relationship(back_populates="todos")

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "status": "pending",
                "user_id": 1,
                "created_at": "2026-02-07T10:35:00Z",
                "updated_at": "2026-02-07T10:35:00Z"
            }
        }
```

---

## Pydantic Schemas (API Request/Response)

### Authentication Schemas

```python
from pydantic import BaseModel, EmailStr, Field, validator
import re

class SignupRequest(BaseModel):
    """Signup request payload (FR-001, FR-002, FR-003)."""
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @validator("password")
    def validate_password(cls, v):
        """Enforce password requirements: uppercase, lowercase, number."""
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one number")
        return v

class SigninRequest(BaseModel):
    """Signin request payload (FR-006)."""
    email: EmailStr
    password: str

class AuthResponse(BaseModel):
    """Authentication response with JWT token (FR-007)."""
    token: str
    user_id: int
    email: str
    expires_in: int  # Seconds until token expiration
```

### Todo Schemas

```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class TodoCreate(BaseModel):
    """Create todo request (FR-014)."""
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)

class TodoUpdate(BaseModel):
    """Update todo request (FR-022)."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: Optional[str] = Field(default=None, pattern="^(pending|complete)$")

class TodoResponse(BaseModel):
    """Todo response (all fields)."""
    id: int
    title: str
    description: Optional[str]
    status: str
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # Enable ORM mode
```

---

## Database Queries (User-Specific Filtering)

All todo queries MUST filter by `user_id` to enforce data isolation (FR-019, FR-024):

### List User's Todos
```python
def get_user_todos(session: Session, user_id: int) -> list[Todo]:
    """Retrieve all todos for a specific user (FR-018, FR-019)."""
    statement = select(Todo).where(Todo.user_id == user_id).order_by(Todo.created_at.desc())
    return session.exec(statement).all()
```

### Get Single Todo (with ownership check)
```python
def get_todo_by_id(session: Session, todo_id: int, user_id: int) -> Optional[Todo]:
    """
    Retrieve a single todo, verifying ownership (FR-024, FR-025).
    Returns None if todo doesn't exist or doesn't belong to user.
    """
    statement = select(Todo).where(Todo.id == todo_id, Todo.user_id == user_id)
    return session.exec(statement).first()
```

### Update Todo (with ownership check)
```python
def update_todo(session: Session, todo_id: int, user_id: int, updates: dict) -> Optional[Todo]:
    """
    Update a todo, verifying ownership (FR-022, FR-024, FR-025).
    Returns None if todo doesn't exist or doesn't belong to user.
    """
    todo = get_todo_by_id(session, todo_id, user_id)
    if not todo:
        return None  # Caller should return 403 or 404

    for key, value in updates.items():
        setattr(todo, key, value)

    todo.updated_at = datetime.utcnow()
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo
```

### Delete Todo (with ownership check)
```python
def delete_todo(session: Session, todo_id: int, user_id: int) -> bool:
    """
    Delete a todo, verifying ownership (FR-023, FR-024, FR-025).
    Returns True if deleted, False if not found or not owned by user.
    """
    todo = get_todo_by_id(session, todo_id, user_id)
    if not todo:
        return False  # Caller should return 403 or 404

    session.delete(todo)
    session.commit()
    return True
```

---

## Migration Strategy

### Initial Migration (Alembic)

```sql
-- V001: Create users and todos tables

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);

CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description VARCHAR(1000),
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'complete')),
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_todos_user_id ON todos(user_id);
```

### Rollback Strategy

```sql
-- Rollback V001: Drop tables

DROP TABLE IF EXISTS todos CASCADE;
DROP TABLE IF EXISTS users CASCADE;
```

---

## Data Integrity Rules

1. **User Email Uniqueness** (FR-005):
   - Enforced by UNIQUE constraint on `users.email`
   - Application performs case-insensitive check (lowercase before insert)

2. **Todo Ownership** (FR-015, FR-019):
   - Every todo MUST have a valid `user_id`
   - Foreign key constraint ensures referential integrity
   - Index on `user_id` enables efficient filtering

3. **Status Validity** (FR-017):
   - CHECK constraint ensures status is 'pending' or 'complete'
   - Application validates before update

4. **Timestamp Consistency**:
   - `created_at` set once on creation (immutable)
   - `updated_at` automatically updated on every modification

5. **Cascade Delete** (future feature):
   - When user deleted, all their todos are automatically deleted
   - Prevents orphaned todos

---

## Performance Considerations

1. **Indexes**:
   - `users.email`: Fast login lookups
   - `todos.user_id`: Fast user-specific todo queries (most common operation)

2. **Query Optimization**:
   - Always filter todos by `user_id` first (indexed)
   - Use `select()` with specific columns for large result sets
   - Consider pagination when user has >100 todos (future optimization)

3. **Connection Pooling** (Neon-specific):
   - Pool size: 5 (small for serverless)
   - Max overflow: 10 (handle bursts)
   - Pre-ping: enabled (detect stale connections)

---

## Security Constraints

1. **Password Storage** (FR-004):
   - NEVER store plaintext passwords
   - NEVER expose `hashed_password` in API responses
   - Use bcrypt with cost factor 12

2. **Data Isolation** (FR-019, FR-024, FR-025):
   - ALWAYS filter by `user_id` from JWT token
   - NEVER trust `user_id` from request body/query params
   - Return 403 Forbidden for unauthorized access attempts

3. **SQL Injection Prevention** (FR-031):
   - ALWAYS use parameterized queries (SQLModel handles this)
   - NEVER concatenate user input into SQL strings

---

## Constitution Compliance

✅ **Spec-Driven Development**: All entities, fields, and validation rules derived from spec requirements (FR-001 through FR-037)

✅ **Security-First Architecture**: User ownership enforced at schema level (foreign keys, indexes), password hashing required, no plaintext secrets

✅ **Clear Separation of Concerns**: Database schema independent of API layer; validation rules exist at both database (constraints) and application (Pydantic) layers

✅ **Task Ownership Enforcement**: `user_id` foreign key on todos table, indexed for performance, cascading deletes for integrity

✅ **RESTful API Conventions**: Pydantic schemas align with HTTP semantics (Create/Update/Response)

This data model provides the foundation for implementing all 37 functional requirements from the specification while maintaining strict data isolation and security.
