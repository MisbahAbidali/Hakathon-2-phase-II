# Research: Task API with JWT Authentication

**Feature**: Task API with JWT Authentication
**Date**: 2026-02-08
**Status**: Complete

## Research Questions

Based on Technical Context and implementation requirements:

1. **JWT Validation in FastAPI**: Best practices for dependency-based authentication
2. **SQLModel with Neon PostgreSQL**: Connection configuration for serverless
3. **User Isolation Patterns**: Database-level filtering strategies
4. **Error Handling Standards**: HTTP status code conventions

## Findings

### 1. JWT Validation in FastAPI

**Decision**: Implement JWT validation as a FastAPI dependency using PyJWT library

**Rationale**:
- FastAPI's dependency injection allows reusable authentication across all endpoints
- PyJWT is the industry-standard Python library for JWT handling
- Dependencies can be applied per-router or per-endpoint for flexibility

**Implementation Pattern**:
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

security = HTTPBearer()

async def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, BETTER_AUTH_SECRET, algorithms=["HS256"])
        user_id = payload.get("sub") or payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token: missing user claim")
        return user_id
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

**Alternatives Considered**:
- Middleware approach: Would apply to all routes including health checks, requiring exclusion logic
- Manual parsing in each endpoint: Violates DRY principle

---

### 2. SQLModel with Neon PostgreSQL

**Decision**: Use SQLModel with psycopg2-binary driver and NullPool for serverless

**Rationale**:
- SQLModel combines SQLAlchemy ORM with Pydantic validation
- psycopg2-binary is the standard PostgreSQL driver for Python
- NullPool prevents stale connections in serverless environments

**Connection Configuration**:
```python
from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.pool import NullPool

engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,  # No connection pooling for serverless
    echo=APP_ENV == "development"
)
```

**Alternatives Considered**:
- Standard connection pool: Can cause connection leaks in serverless
- asyncpg: Adds complexity for async-only operations

---

### 3. User Isolation Patterns

**Decision**: Enforce user isolation at two levels - dependency validation and database query filtering

**Rationale**:
- Defense-in-depth approach ensures security even if one layer fails
- URL user_id validation prevents obvious mismatch attacks
- Database filtering prevents any data leakage

**Implementation Pattern**:
```python
@router.get("/users/{user_id}/tasks/{task_id}")
async def get_task(
    user_id: str,
    task_id: int,
    authenticated_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    # Level 1: URL validation
    if user_id != authenticated_user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Level 2: Database filtering
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == authenticated_user_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
```

**Security Considerations**:
- Return 403 for URL mismatch (authenticated but wrong user)
- Return 404 for missing tasks (don't reveal existence to other users)

---

### 4. Error Handling Standards

**Decision**: Use FastAPI exception handlers with standardized error response schema

**Error Response Schema**:
```python
class ErrorResponse(BaseModel):
    error: str      # Error type
    message: str    # Human-readable description
    details: dict   # Optional context
```

**Status Code Mapping**:

| Scenario | HTTP Status | Error Type |
|----------|-------------|------------|
| No token provided | 401 | Unauthorized |
| Expired token | 401 | Unauthorized |
| Invalid token | 401 | Unauthorized |
| URL user_id ≠ JWT user_id | 403 | Forbidden |
| Task doesn't exist | 404 | NotFound |
| Task belongs to other user | 404 | NotFound |
| Missing required field | 400 | BadRequest |
| Invalid field type | 422 | ValidationError |
| Database unreachable | 503 | ServiceUnavailable |
| Unexpected error | 500 | InternalServerError |

---

## Environment Variables

**Required Variables**:
- `DATABASE_URL`: PostgreSQL connection string (Neon format)
- `BETTER_AUTH_SECRET`: JWT signing secret (shared with Better Auth)
- `CORS_ORIGINS`: Comma-separated list of allowed origins

**Optional Variables**:
- `APP_ENV`: development | production (default: development)
- `LOG_LEVEL`: INFO | DEBUG | WARNING | ERROR (default: INFO)

---

## Resolved Clarifications

All technical questions resolved. No NEEDS CLARIFICATION items remain.

| Question | Resolution |
|----------|------------|
| JWT algorithm | HS256 (symmetric, shared secret) |
| Token claims | Use `sub` or `user_id` claim for user identification |
| Connection pooling | NullPool for serverless compatibility |
| Error response format | Standardized JSON with error, message, details |
