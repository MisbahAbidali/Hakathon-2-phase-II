# Research: Core Todo Backend with User Isolation

**Feature**: Core Todo Backend with User Isolation
**Date**: 2026-02-08
**Status**: Complete

## Research Questions

Based on Technical Context unknowns and implementation requirements, the following areas required investigation:

1. **JWT Validation in FastAPI**: Best practices for middleware implementation and user extraction
2. **SQLModel with Neon PostgreSQL**: Connection pooling and cold start optimization
3. **User Isolation Patterns**: Database-level filtering strategies for multi-tenant applications
4. **Error Handling Standards**: HTTP status code conventions for authentication and authorization failures
5. **Testing Strategies**: Approaches for testing JWT-protected endpoints

## Findings

### 1. JWT Validation in FastAPI

**Decision**: Implement JWT validation as a FastAPI dependency using PyJWT library

**Rationale**:
- FastAPI's dependency injection system allows reusable authentication across all endpoints
- PyJWT is the industry-standard Python library for JWT handling (used by Better Auth backend integration)
- Dependencies can be scoped globally (app-level) or per-router for flexibility

**Implementation Pattern**:
```python
# auth/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from config import JWT_SECRET

security = HTTPBearer()

async def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Extract and validate user ID from JWT token"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("sub") or payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token: missing user claim")
        return user_id
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

**Usage in Endpoints**:
```python
@router.get("/tasks")
async def list_tasks(user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    tasks = db.query(Task).filter(Task.user_id == user_id).all()
    return tasks
```

**Alternatives Considered**:
- **Middleware approach**: Would apply to all routes including health checks and docs, requiring exclusion logic. Dependency approach is more selective and testable.
- **Manual token parsing in each endpoint**: Violates DRY principle and increases error risk. Dependency centralizes validation logic.

**References**:
- FastAPI Security documentation: https://fastapi.tiangolo.com/tutorial/security/
- PyJWT documentation: https://pyjwt.readthedocs.io/

---

### 2. SQLModel with Neon PostgreSQL

**Decision**: Use SQLModel with asyncpg driver and connection pooling via SQLAlchemy engine

**Rationale**:
- SQLModel combines SQLAlchemy ORM with Pydantic validation, integrating seamlessly with FastAPI
- asyncpg is the fastest PostgreSQL driver for Python, supporting async/await patterns
- Neon Serverless PostgreSQL supports standard PostgreSQL protocol, fully compatible with SQLAlchemy
- Connection pooling mitigates cold start latency by reusing connections

**Connection Configuration**:
```python
# database.py
from sqlmodel import create_engine, Session
from sqlalchemy.pool import NullPool  # For serverless, use NullPool to avoid connection leaks

DATABASE_URL = os.getenv("DATABASE_URL")

# For serverless: disable connection pooling or use minimal pool
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,  # No connection pooling for serverless
    echo=True  # Log SQL queries (disable in production)
)

def get_db():
    """Dependency for database sessions"""
    with Session(engine) as session:
        yield session
```

**Cold Start Optimization**:
- Use `NullPool` to avoid stale connections in serverless environments
- Alternatively, use small pool size (max_overflow=0, pool_size=1) for minimal persistent connections
- Neon's compute autoscaling handles connection scaling automatically

**Alternatives Considered**:
- **Standard connection pool (QueuePool)**: Can cause connection leaks in serverless if functions timeout. NullPool creates connections on-demand and closes immediately.
- **PgBouncer as connection pooler**: Adds infrastructure complexity for hackathon scope. Neon's built-in pooling sufficient for 100 concurrent users.

**References**:
- SQLModel documentation: https://sqlmodel.tiangolo.com/
- Neon Serverless best practices: https://neon.tech/docs/guides/sqlalchemy
- SQLAlchemy connection pooling: https://docs.sqlalchemy.org/en/20/core/pooling.html

---

### 3. User Isolation Patterns

**Decision**: Enforce user isolation at two levels: dependency validation and database query filtering

**Rationale**:
- **Dependency Level**: Validate that the `user_id` in the URL matches the JWT token's user ID before any database query
- **Database Level**: Always filter queries with `WHERE user_id = {authenticated_user_id}` to prevent data leakage even if application logic fails
- Defense-in-depth approach ensures security even if middleware is bypassed or misconfigured

**Implementation Pattern**:
```python
# routers/tasks.py
@router.get("/users/{user_id}/tasks/{task_id}")
async def get_task(
    user_id: str,  # From URL path
    task_id: int,
    authenticated_user_id: str = Depends(get_current_user_id),  # From JWT
    db: Session = Depends(get_db)
):
    # Validate URL user_id matches JWT user_id
    if user_id != authenticated_user_id:
        raise HTTPException(status_code=403, detail="Forbidden: cannot access other user's data")

    # Database query with user_id filter (defense in depth)
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == authenticated_user_id  # Always filter by owner
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task
```

**Security Considerations**:
- Return 403 Forbidden when authenticated user attempts to access another user's resource in URL
- Return 404 Not Found when task doesn't exist or doesn't belong to user (don't reveal existence)
- Never trust URL parameters alone—always validate against JWT claims
- Database foreign key constraint on `user_id` prevents orphaned tasks

**Alternatives Considered**:
- **Application-level only**: Risky if middleware bypassed or forgotten on new endpoints. Database filtering is mandatory defense-in-depth.
- **Database views per user**: Adds schema complexity and doesn't scale for multi-tenant patterns. Parameterized queries are simpler and more flexible.

**References**:
- OWASP Broken Access Control: https://owasp.org/Top10/A01_2021-Broken_Access_Control/
- Multi-tenancy patterns: https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/considerations/tenancy-models

---

### 4. Error Handling Standards

**Decision**: Use FastAPI exception handlers with standardized error response schema

**Rationale**:
- Consistent error format improves API usability and debugging
- HTTP status codes convey error category (4xx client errors, 5xx server errors)
- Human-readable messages help frontend display appropriate user feedback
- Exception handlers centralize error formatting logic

**Error Response Schema**:
```python
# schemas/error.py
from pydantic import BaseModel

class ErrorResponse(BaseModel):
    error: str          # Error type (e.g., "Unauthorized", "ValidationError")
    message: str        # Human-readable description
    details: dict = {}  # Optional additional context (e.g., field errors)
```

**Status Code Mapping**:
| Scenario | HTTP Status | Error Type | Message Example |
|----------|-------------|------------|-----------------|
| No token provided | 401 | Unauthorized | "Missing authentication token" |
| Expired token | 401 | Unauthorized | "Token expired" |
| Invalid token signature | 401 | Unauthorized | "Invalid token" |
| URL user_id ≠ JWT user_id | 403 | Forbidden | "Forbidden: cannot access other user's data" |
| Task doesn't exist | 404 | NotFound | "Task not found" |
| Task belongs to other user | 404 | NotFound | "Task not found" (don't reveal existence) |
| Missing required field | 400 | BadRequest | "Validation error: title is required" |
| Invalid field type | 422 | ValidationError | "Validation error: status must be 'pending', 'in_progress', or 'completed'" |
| Database unreachable | 503 | ServiceUnavailable | "Service temporarily unavailable" |
| Unexpected error | 500 | InternalServerError | "An unexpected error occurred" |

**Exception Handler Example**:
```python
# main.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.status_code,
            "message": exc.detail
        }
    )
```

**Alternatives Considered**:
- **Generic error messages**: Reduces debugging capability. Specific messages improve developer experience.
- **Stack traces in responses**: Security risk exposing internal implementation. Log stack traces server-side only.

**References**:
- FastAPI exception handling: https://fastapi.tiangolo.com/tutorial/handling-errors/
- HTTP status code semantics: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status

---

### 5. Testing Strategies

**Decision**: Use pytest with httpx test client and pytest-asyncio for async support

**Rationale**:
- pytest is Python's de facto testing framework with rich plugin ecosystem
- httpx.AsyncClient mimics real HTTP requests while testing FastAPI apps in-memory
- pytest fixtures enable reusable test setup (database, authenticated clients, mock users)
- Test database can be isolated using transactions (rollback after each test)

**Testing Layers**:

**Unit Tests** (auth/jwt_middleware.py):
```python
def test_jwt_decode_valid_token():
    token = create_test_token(user_id="user-123", exp=time.time() + 3600)
    user_id = decode_jwt(token)
    assert user_id == "user-123"

def test_jwt_decode_expired_token():
    token = create_test_token(user_id="user-123", exp=time.time() - 1)
    with pytest.raises(HTTPException) as exc:
        decode_jwt(token)
    assert exc.value.status_code == 401
```

**Integration Tests** (routers/tasks.py):
```python
@pytest.mark.asyncio
async def test_create_task_authenticated(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/users/user-123/tasks",
        json={"title": "Test task", "status": "pending"},
        headers=auth_headers  # Includes valid JWT for user-123
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test task"
    assert data["user_id"] == "user-123"

@pytest.mark.asyncio
async def test_list_tasks_user_isolation(client: AsyncClient, db: Session):
    # Create tasks for two different users
    db.add(Task(title="User A task", user_id="user-a"))
    db.add(Task(title="User B task", user_id="user-b"))
    db.commit()

    # User A retrieves tasks
    auth_headers_a = create_auth_headers(user_id="user-a")
    response = await client.get("/api/users/user-a/tasks", headers=auth_headers_a)
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "User A task"
```

**Contract Tests** (OpenAPI compliance):
```python
def test_openapi_schema_compliance(app: FastAPI):
    """Verify generated OpenAPI schema matches documented contract"""
    schema = app.openapi()
    assert "/api/users/{user_id}/tasks" in schema["paths"]
    assert "post" in schema["paths"]["/api/users/{user_id}/tasks"]
    # Validate request/response schemas match contracts/openapi.yaml
```

**Test Fixtures** (conftest.py):
```python
@pytest.fixture
def db() -> Session:
    """In-memory test database with rollback after each test"""
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
        session.rollback()

@pytest.fixture
def client(db: Session) -> AsyncClient:
    """HTTP client with test database dependency override"""
    app.dependency_overrides[get_db] = lambda: db
    return AsyncClient(app=app, base_url="http://test")

@pytest.fixture
def auth_headers(user_id: str = "user-123") -> dict:
    """Generate valid JWT token for testing"""
    token = create_test_token(user_id=user_id)
    return {"Authorization": f"Bearer {token}"}
```

**Alternatives Considered**:
- **Manual curl testing**: Not repeatable, no CI/CD integration. Automated tests essential for regression prevention.
- **Mocking database**: Hides real database behavior (queries, constraints). Integration tests with real DB more reliable.
- **TestClient (sync) instead of AsyncClient**: Doesn't support async endpoints. FastAPI supports both but async is preferred for I/O-bound operations.

**References**:
- pytest documentation: https://docs.pytest.org/
- FastAPI testing: https://fastapi.tiangolo.com/tutorial/testing/
- pytest-asyncio: https://pytest-asyncio.readthedocs.io/

---

## Summary of Decisions

| Area | Decision | Key Benefit |
|------|----------|-------------|
| **JWT Validation** | FastAPI dependency with PyJWT | Centralized, reusable, testable auth logic |
| **Database** | SQLModel + asyncpg + NullPool | Type-safe ORM, serverless-optimized, no stale connections |
| **User Isolation** | Dependency + database-level filtering | Defense-in-depth security, prevents data leakage |
| **Error Handling** | Standardized schema with semantic status codes | Consistent API, better DX/UX |
| **Testing** | pytest + httpx + fixtures | Automated, repeatable, CI/CD-ready |

**All research questions resolved. Ready for Phase 1 (Design & Contracts).**
