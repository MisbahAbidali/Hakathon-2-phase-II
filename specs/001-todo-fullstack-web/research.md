# Research: Todo Full-Stack Web Application

**Feature**: 001-todo-fullstack-web
**Created**: 2026-02-07
**Purpose**: Resolve technical unknowns and establish best practices for implementation

## Research Questions

### 1. Better Auth + JWT Integration with FastAPI Backend

**Question**: How do Better Auth (frontend) and FastAPI (backend) share JWT validation?

**Decision**: Use shared secret approach with Better Auth configured to issue standard JWT tokens that FastAPI can verify independently.

**Rationale**:
- Better Auth JWT plugin generates RFC 7519-compliant JWT tokens
- FastAPI can verify these tokens using PyJWT library with shared secret
- No session state required on backend (stateless design per constitution)
- Better Auth handles token generation/refresh; FastAPI only validates

**Implementation Approach**:
1. Configure Better Auth with `jwt` plugin enabled in Next.js frontend
2. Set `BETTER_AUTH_SECRET` environment variable (shared secret)
3. On successful signin, Better Auth issues JWT with payload: `{user_id, email, exp}`
4. Frontend includes token in `Authorization: Bearer <token>` header
5. FastAPI middleware extracts token, verifies signature using same `BETTER_AUTH_SECRET` (via env var `JWT_SECRET`)
6. Middleware decodes token to get `user_id` and attaches to request context
7. All protected routes access `user_id` from request context for filtering

**Alternatives Considered**:
- **Better Auth sessions with server-side validation**: Rejected - requires stateful backend, violates constitution
- **OAuth2 flow with authorization code**: Rejected - too complex for initial version, email/password sufficient per spec assumptions
- **Separate auth service**: Rejected - adds unnecessary complexity for single-application architecture

**References**:
- Better Auth JWT documentation: https://www.better-auth.com/docs/plugins/jwt
- PyJWT library: https://pyjwt.readthedocs.io/

---

### 2. Neon Serverless PostgreSQL Connection Management

**Question**: How to configure SQLModel/SQLAlchemy for Neon serverless with optimal connection handling?

**Decision**: Use connection pooling with serverless-optimized settings and handle cold starts gracefully.

**Rationale**:
- Neon serverless has different connection characteristics than traditional Postgres
- Scale-to-zero means connections may be cold on first request
- Connection pooling reduces overhead but must account for serverless constraints

**Implementation Approach**:
1. Use `DATABASE_URL` from environment (format: `postgresql://user:pass@host/db?sslmode=require`)
2. Configure SQLAlchemy engine with serverless-friendly pool settings:
   - `pool_size=5` (small pool for serverless)
   - `max_overflow=10` (allow burst capacity)
   - `pool_timeout=30` (longer timeout for cold starts)
   - `pool_recycle=300` (5 minutes - prevent stale connections)
   - `pool_pre_ping=True` (verify connection health before use)
3. Enable SSL mode (required by Neon)
4. Implement retry logic for connection failures (cold start handling)
5. Use SQLModel's `create_engine()` with these settings

**Alternatives Considered**:
- **Direct psycopg2 connections without pooling**: Rejected - inefficient, creates connection per request
- **External connection pooler (PgBouncer)**: Rejected - adds operational complexity, Neon has built-in pooling
- **Serverless-friendly ORMs (Prisma)**: Rejected - spec requires SQLModel for type safety with FastAPI

**Best Practices**:
- Always use parameterized queries (SQLModel handles this)
- Close sessions explicitly in FastAPI dependencies
- Monitor connection pool usage (Neon console metrics)
- Test cold start scenarios in development

**References**:
- Neon connection docs: https://neon.tech/docs/connect/connect-from-any-app
- SQLAlchemy pooling: https://docs.sqlalchemy.org/en/20/core/pooling.html

---

### 3. SQLModel Schema Design for User and Todo Entities

**Question**: How to design SQLModel models to enforce user ownership and data isolation?

**Decision**: Use foreign key constraints with indexed user_id column on todos table, cascading deletes, and row-level filtering in queries.

**Rationale**:
- Database-level enforcement provides defense in depth (not just app-level)
- Indexes on user_id enable efficient filtering for user-specific queries
- Cascade delete simplifies user deletion (if implemented in future)
- SQLModel's SQLAlchemy integration supports all these features

**Schema Design**:

```python
# User model
class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    hashed_password: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to todos (not materialized in DB, for ORM convenience)
    todos: list["Todo"] = Relationship(back_populates="owner", cascade_delete=True)

# Todo model
class Todo(SQLModel, table=True):
    __tablename__ = "todos"

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    status: str = Field(default="pending", regex="^(pending|complete)$")
    user_id: int = Field(foreign_key="users.id", index=True)  # Indexed for performance
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})

    # Relationship to user
    owner: User | None = Relationship(back_populates="todos")
```

**Validation Rules** (from spec FR-027, FR-028, FR-003):
- Title: required, max 200 chars
- Description: optional, max 1000 chars
- Status: enum ("pending", "complete")
- Password: min 8 chars, at least 1 uppercase, 1 lowercase, 1 number (validated before hashing)
- Email: standard email format validation

**Alternatives Considered**:
- **Composite primary keys (user_id, todo_id)**: Rejected - complicates foreign key references
- **Soft deletes with is_deleted flag**: Rejected - not in spec requirements, adds complexity
- **JSONB column for todo metadata**: Rejected - spec defines fixed schema

**References**:
- SQLModel documentation: https://sqlmodel.tiangolo.com/
- SQLAlchemy relationships: https://docs.sqlalchemy.org/en/20/orm/relationships.html

---

### 4. FastAPI JWT Authentication Middleware

**Question**: How to implement reusable JWT verification middleware that extracts user_id for all protected routes?

**Decision**: Use FastAPI dependency injection with a custom `get_current_user` dependency that validates JWT and returns user object.

**Rationale**:
- FastAPI dependencies are composable and testable
- Centralizes authentication logic (DRY principle)
- Type-safe: returns User object, enabling IDE autocomplete
- Easy to apply to routes with `Depends()` annotation

**Implementation Approach**:

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from sqlmodel import Session

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token: missing user_id")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Fetch user from database
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user

# Usage in route:
@app.get("/api/todos")
async def list_todos(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    todos = session.exec(select(Todo).where(Todo.user_id == current_user.id)).all()
    return todos
```

**Alternatives Considered**:
- **Global middleware that modifies request state**: Rejected - less type-safe, harder to test
- **Decorator pattern**: Rejected - FastAPI dependencies are more idiomatic
- **Third-party FastAPI auth libraries**: Rejected - adds dependency, custom solution is straightforward

**Security Considerations**:
- Always verify token signature
- Check token expiration
- Handle all JWT exceptions gracefully with appropriate error messages
- Never expose internal errors (e.g., database connection issues) in auth failures

**References**:
- FastAPI security docs: https://fastapi.tiangolo.com/tutorial/security/
- PyJWT documentation: https://pyjwt.readthedocs.io/

---

### 5. Next.js App Router Integration with Better Auth

**Question**: How to integrate Better Auth into Next.js 16+ App Router architecture?

**Decision**: Use Better Auth React hooks and server actions, with client-side token storage and API client configuration.

**Rationale**:
- App Router uses React Server Components by default; Better Auth provides both client and server utilities
- Client-side token storage (cookies or local storage) enables API calls from browser
- Server actions can handle auth mutations (signup, signin) securely

**Implementation Approach**:

1. **Installation & Configuration**:
   ```bash
   npm install better-auth
   ```

2. **Auth Configuration** (`lib/auth.ts`):
   ```typescript
   import { createAuthClient } from "better-auth/react";

   export const authClient = createAuthClient({
     baseURL: process.env.NEXT_PUBLIC_API_URL,
     plugins: [jwt()]
   });
   ```

3. **Signup/Signin Pages** (App Router):
   - `/app/auth/signup/page.tsx`: Form with email/password, calls `authClient.signUp()`
   - `/app/auth/signin/page.tsx`: Form with email/password, calls `authClient.signIn()`
   - On success, Better Auth stores JWT in httpOnly cookie (secure) or localStorage (fallback)

4. **Protected Routes** (middleware or layout):
   - Check for valid token on client
   - Redirect to `/auth/signin` if not authenticated

5. **API Client** (`lib/api.ts`):
   ```typescript
   export async function apiClient(endpoint: string, options: RequestInit = {}) {
     const token = authClient.getToken();
     return fetch(`${process.env.NEXT_PUBLIC_API_URL}${endpoint}`, {
       ...options,
       headers: {
         ...options.headers,
         'Authorization': `Bearer ${token}`,
         'Content-Type': 'application/json'
       }
     });
   }
   ```

**Alternatives Considered**:
- **NextAuth.js**: Rejected - Better Auth explicitly specified in constraints
- **Manual JWT handling**: Rejected - Better Auth provides tested implementation
- **Server-side session management**: Rejected - backend must be stateless per constitution

**Best Practices**:
- Use httpOnly cookies for token storage (XSS protection)
- Implement CSRF protection for auth endpoints
- Clear tokens on logout
- Handle token refresh proactively (before expiration)

**References**:
- Better Auth docs: https://www.better-auth.com/docs/
- Next.js App Router: https://nextjs.org/docs/app

---

### 6. CORS Configuration for Frontend-Backend Communication

**Question**: How to configure CORS in FastAPI to allow Next.js frontend requests during development and production?

**Decision**: Use FastAPI's CORSMiddleware with environment-specific allowed origins.

**Rationale**:
- Development: Frontend runs on `localhost:3000`, backend on `localhost:8000` (different origins)
- Production: Frontend and backend may be on different domains
- CORS must allow credentials (cookies) for Better Auth

**Implementation Approach**:

```python
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# CORS configuration from environment
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,  # ["http://localhost:3000"] in dev
    allow_credentials=True,      # Required for cookies/auth headers
    allow_methods=["*"],         # GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],         # Authorization, Content-Type, etc.
)
```

**Environment Configuration**:
- Development: `CORS_ORIGINS=http://localhost:3000`
- Production: `CORS_ORIGINS=https://your-frontend-domain.com`

**Alternatives Considered**:
- **Wildcard origin (*)**: Rejected - insecure, doesn't work with credentials
- **Proxy configuration in Next.js**: Rejected - adds complexity, direct API calls preferred

**Security Considerations**:
- Never use wildcard `*` with `allow_credentials=True`
- Validate origin values from environment
- Consider adding CORS preflight caching in production

**References**:
- FastAPI CORS docs: https://fastapi.tiangolo.com/tutorial/cors/
- MDN CORS guide: https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS

---

### 7. Testing Strategy for Multi-User Full-Stack Application

**Question**: What testing approach ensures auth, data isolation, and API correctness?

**Decision**: Three-tier testing strategy: unit tests (models/utils), integration tests (API endpoints with auth), and end-to-end tests (full workflow).

**Rationale**:
- Unit tests validate individual components (password hashing, validation)
- Integration tests verify API behavior with authentication (most critical for this app)
- E2E tests confirm full user journeys work end-to-end

**Testing Stack**:
- **Backend**: `pytest` with `pytest-asyncio` for FastAPI async tests
- **Frontend**: `Jest` + `React Testing Library` for component tests, `Playwright` for E2E
- **Database**: In-memory SQLite for fast unit tests, test Neon instance for integration

**Key Test Scenarios** (from spec success criteria):
1. **Authentication**:
   - Signup with valid/invalid credentials
   - Signin with correct/incorrect password
   - Token expiration handling
   - Logout clears token

2. **Data Isolation** (CRITICAL):
   - User A cannot see User B's todos
   - User A cannot update/delete User B's todos
   - API returns 403 for unauthorized access attempts

3. **CRUD Operations**:
   - Create todo (with auth)
   - List todos (filtered by user)
   - Update todo status
   - Edit todo details
   - Delete todo

4. **API Contracts**:
   - Correct HTTP status codes
   - Error messages are human-readable
   - Response format is consistent

**Example Integration Test** (FastAPI + pytest):
```python
def test_user_cannot_access_other_user_todos(client, db_session):
    # Create two users and todos
    user1 = create_user(db_session, "user1@test.com")
    user2 = create_user(db_session, "user2@test.com")

    todo1 = create_todo(db_session, user1.id, "User 1 todo")
    todo2 = create_todo(db_session, user2.id, "User 2 todo")

    # User1 tries to access User2's todo
    token1 = create_token(user1.id)
    response = client.get(
        f"/api/todos/{todo2.id}",
        headers={"Authorization": f"Bearer {token1}"}
    )

    assert response.status_code == 403
    assert "Forbidden" in response.json()["detail"]
```

**Alternatives Considered**:
- **Only E2E tests**: Rejected - slow, brittle, poor feedback
- **Only unit tests**: Rejected - doesn't verify integration/auth
- **Manual testing**: Rejected - not repeatable, violates constitution

**References**:
- Pytest FastAPI: https://fastapi.tiangolo.com/tutorial/testing/
- React Testing Library: https://testing-library.com/docs/react-testing-library/intro/

---

## Technology Decisions Summary

| Area | Technology | Rationale |
|------|-----------|-----------|
| **Frontend Framework** | Next.js 16+ (App Router) | Specified in constraints; modern React with SSR/SSG capabilities |
| **Frontend Auth** | Better Auth with JWT plugin | Specified in constraints; handles token generation/storage |
| **Backend Framework** | FastAPI (Python) | Specified in constraints; async, type-safe, auto-docs |
| **ORM** | SQLModel | Specified in constraints; integrates with FastAPI/Pydantic |
| **Database** | Neon Serverless PostgreSQL | Specified in constraints; serverless, autoscaling |
| **JWT Library (Backend)** | PyJWT | De facto standard for Python JWT handling |
| **Password Hashing** | Passlib with bcrypt | Industry standard, OWASP recommended |
| **Testing (Backend)** | pytest + pytest-asyncio | Standard for Python async testing |
| **Testing (Frontend)** | Jest + React Testing Library | Standard for React component testing |
| **CORS Middleware** | FastAPI CORSMiddleware | Built-in, well-supported |

## Next Steps

Phase 1 will use these research findings to create:
1. **data-model.md**: Complete SQLModel schemas with validation rules
2. **contracts/**: OpenAPI specification for all 11 API endpoints
3. **quickstart.md**: Setup instructions for developers

All decisions align with constitution principles and spec requirements.
