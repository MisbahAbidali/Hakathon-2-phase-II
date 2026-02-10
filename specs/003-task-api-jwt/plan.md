# Implementation Plan: Task API with JWT Authentication

**Branch**: `003-task-api-jwt` | **Date**: 2026-02-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-task-api-jwt/spec.md`

## Summary

Implement a secure RESTful CRUD API for todo task management with JWT-based authentication and strict per-user data isolation. The backend uses Python FastAPI with SQLModel ORM to persist tasks in Neon Serverless PostgreSQL. Every request requires a valid JWT token, and all database queries filter by the authenticated user's ID to prevent cross-user data access.

**Technical Approach**:
- Load configuration from `.env` using python-dotenv with startup validation
- JWT middleware validates tokens using BETTER_AUTH_SECRET and extracts user identity
- Task SQLModel includes `user_id` foreign key for ownership enforcement
- All CRUD operations filter queries by `user_id = {authenticated_user_id}` at database level
- REST endpoints return proper HTTP status codes (200, 201, 204, 400, 401, 403, 404, 422, 500)

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI (latest stable), SQLModel (latest stable), PyJWT, Pydantic, psycopg2-binary (PostgreSQL driver), python-dotenv
**Storage**: Neon Serverless PostgreSQL (persistent cloud database)
**Testing**: Manual testing via Swagger UI, pytest with pytest-asyncio for automated tests
**Target Platform**: Linux server (Docker container, cloud hosting compatible)
**Project Type**: Web application (backend API only)
**Performance Goals**: <500ms p95 for task creation, <1s for retrieving up to 1000 tasks, handle 100 concurrent users
**Constraints**: Stateless backend (no in-memory session storage), JWT-only authentication, user data isolation 100% enforced, all secrets in environment variables
**Scale/Scope**: Single-user to 100+ concurrent users, ~6 API endpoints (CRUD + toggle + health), 1 database table (tasks)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### I. Spec-Driven Development ✅
- [x] Feature has `spec.md` in `specs/003-task-api-jwt/spec.md`
- [x] All requirements documented with acceptance criteria (FR-001 to FR-014)
- [x] Implementation will be traceable to spec via task references

### II. Security-First Architecture ✅
- [x] All API endpoints will validate JWT tokens before processing
- [x] User data isolation enforced at database query level (WHERE user_id = {jwt_user_id})
- [x] JWT secret stored in environment variable (BETTER_AUTH_SECRET)
- [x] Proper HTTP status codes for auth failures (401 Unauthorized, 403 Forbidden)

### III. Deterministic Behavior ✅
- [x] All configuration externalized via environment variables (DATABASE_URL, BETTER_AUTH_SECRET, CORS_ORIGINS)
- [x] No hardcoded values differing between environments
- [x] Database operations use SQLModel transactions for consistency
- [x] API responses are deterministic (no random data)

### IV. No Manual Coding ✅
- [x] All code generated via Claude Code agents
- [x] Commits will include co-authorship: `Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>`
- [x] PHR created for this planning session

### V. Clear Separation of Concerns ✅
- [x] Backend communicates with database only via SQLModel ORM
- [x] Authentication handled via JWT tokens
- [x] No shared state between layers (stateless backend)
- [x] API contracts documented in `contracts/` directory

### VI. RESTful API Conventions ✅
- [x] Resources use plural nouns: `/api/users/{user_id}/tasks`
- [x] HTTP methods match intent: GET, POST, PUT, DELETE, PATCH
- [x] Status codes are semantic (200, 201, 204, 400, 401, 403, 404, 422, 500)
- [x] Response bodies use consistent JSON structure
- [x] Error responses include human-readable messages

### VII. Task Ownership Enforcement ✅
- [x] Tasks table will have `user_id` foreign key column
- [x] API endpoints extract user ID from verified JWT token
- [x] All database queries filter by user_id
- [x] Attempting to access another user's tasks returns 403/404 appropriately

**Constitution Compliance Status**: ✅ **ALL GATES PASSED**

## Project Structure

### Documentation (this feature)

```text
specs/003-task-api-jwt/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0 output - JWT validation patterns, SQLModel best practices
├── data-model.md        # Phase 1 output - Task entity schema and relationships
├── quickstart.md        # Phase 1 output - Local development setup instructions
├── contracts/           # Phase 1 output - OpenAPI schema for API endpoints
│   └── openapi.yaml     # Complete API contract
├── checklists/          # Quality validation checklists
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── __init__.py              # Package marker
│   ├── main.py                  # FastAPI application entry point, CORS config, exception handlers
│   ├── config.py                # Environment variable loading and validation
│   ├── database.py              # Database session management, connection pooling for Neon
│   ├── models/
│   │   ├── __init__.py          # TaskStatus enum
│   │   └── task.py              # Task SQLModel with user_id foreign key
│   ├── schemas/
│   │   ├── __init__.py          # Package marker
│   │   ├── task.py              # Pydantic schemas (TaskCreate, TaskUpdate, TaskResponse)
│   │   └── error.py             # Standard error response schema
│   ├── routers/
│   │   ├── __init__.py          # Package marker
│   │   └── tasks.py             # Task CRUD endpoints: POST, GET, PUT, DELETE, PATCH
│   ├── auth/
│   │   ├── __init__.py          # Package marker
│   │   └── dependencies.py      # JWT validation dependency, user ID extraction
│   └── utils/
│       ├── __init__.py          # Package marker
│       └── errors.py            # Custom exception classes (UnauthorizedError, ForbiddenError, NotFoundError)
├── tests/
│   ├── __init__.py              # Package marker
│   └── conftest.py              # pytest fixtures (test database, test client, mock JWT tokens)
├── requirements.txt             # Python dependencies
├── .env.example                 # Template for environment variables
├── .env                         # Local environment variables (gitignored)
├── .gitignore                   # Python-specific ignores
└── README.md                    # Backend setup and running instructions
```

**Structure Decision**: Backend-only API structure following FastAPI best practices. Clear separation of models (database), schemas (API contracts), routers (endpoints), and auth (middleware). This feature focuses exclusively on the backend API layer - frontend is out of scope.

## Complexity Tracking

No constitution violations detected. All design decisions align with constitutional principles.

**Complexity Justification**: N/A - No violations to justify

## Implementation Phases

### Phase 1: Config & Environment
- Load `.env` using python-dotenv
- Validate `DATABASE_URL`, `BETTER_AUTH_SECRET` at startup
- Fail with clear error messages if required variables missing
- Create `.env.example` template

### Phase 2: Database Setup
- Define Task SQLModel with `user_id` field
- Define TaskStatus enum (pending, in_progress, completed)
- Initialize Neon PostgreSQL connection via SQLModel
- Configure NullPool for serverless compatibility
- Auto-create tables on startup

### Phase 3: Auth Layer
- Implement JWT verification as FastAPI dependency
- Decode token using `BETTER_AUTH_SECRET` (HS256 algorithm)
- Extract `user_id` from token claims (`sub` or `user_id`)
- Return 401 for missing/invalid/expired tokens

### Phase 4: Authorization
- Enforce `user_id` match (JWT user_id vs URL user_id)
- Return 403 Forbidden for cross-user access attempts
- Return 404 Not Found for non-existent tasks (no data leakage)

### Phase 5: Task API Endpoints
- POST `/api/users/{user_id}/tasks` - Create task (201)
- GET `/api/users/{user_id}/tasks` - List user's tasks (200)
- GET `/api/users/{user_id}/tasks/{task_id}` - Get single task (200/404)
- PUT `/api/users/{user_id}/tasks/{task_id}` - Update task (200/404)
- PATCH `/api/users/{user_id}/tasks/{task_id}/complete` - Toggle completion (200/404)
- DELETE `/api/users/{user_id}/tasks/{task_id}` - Delete task (204/404)

### Phase 6: App Wiring
- Register task router in main.py with `/api` prefix
- Add health check endpoint `GET /health`
- Configure CORS for frontend origins
- Add exception handlers for validation and server errors

### Phase 7: Testing & Validation
- Verify all endpoints via Swagger UI at `/docs`
- Test JWT-protected endpoints with valid/invalid tokens
- Confirm user isolation (User A cannot see User B's tasks)
- Verify proper error codes (401, 403, 404, 422)

## Done Criteria

- [ ] API runs without configuration errors
- [ ] All secrets loaded from environment variables
- [ ] Tasks are isolated per user (100% enforcement)
- [ ] Swagger UI accessible and functional
- [ ] Health check returns 200 OK
- [ ] No secrets committed to repository
- [ ] All error codes match specification
