# Implementation Plan: Core Todo Backend with User Isolation

**Branch**: `002-todo-backend-isolation` | **Date**: 2026-02-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-todo-backend-isolation/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implement RESTful CRUD API endpoints for todo task management with strict per-user data isolation enforced via JWT authentication. The backend uses Python FastAPI with SQLModel ORM to persist tasks in Neon Serverless PostgreSQL. Every request requires a valid JWT token issued by Better Auth, and all database queries filter by the authenticated user's ID to prevent cross-user data access. The system is stateless, deriving all user context from JWT token claims.

**Technical Approach**:
- JWT middleware validates tokens and extracts user identity before any request processing
- Task SQLModel includes `user_id` foreign key for ownership enforcement
- All CRUD operations filter queries by `user_id = {authenticated_user_id}` at database level
- REST endpoints return proper HTTP status codes (200, 201, 204, 400, 401, 404, 500, 503)
- Connection pooling configured for serverless PostgreSQL to handle cold starts

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI (latest stable), SQLModel (latest stable), PyJWT, Pydantic, asyncpg (PostgreSQL driver)
**Storage**: Neon Serverless PostgreSQL (persistent cloud database)
**Testing**: pytest with pytest-asyncio for async tests, httpx for API testing
**Target Platform**: Linux server (Docker container, cloud hosting compatible)
**Project Type**: Web application (backend API only, no frontend in this feature)
**Performance Goals**: <500ms p95 for task creation, <1s for retrieving up to 1000 tasks, handle 100 concurrent users
**Constraints**: Stateless backend (no in-memory session storage), JWT-only authentication, user data isolation 100% enforced, all secrets in environment variables
**Scale/Scope**: Single-user hackathon demonstration scalable to 100+ concurrent users, ~5 API endpoints (CRUD + complete), 1 database table (tasks), 1 authentication middleware

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### I. Spec-Driven Development ✅
- [x] Feature has `spec.md` in `specs/002-todo-backend-isolation/spec.md`
- [x] All requirements documented with acceptance criteria
- [x] Implementation will be traceable to spec via task references

### II. Security-First Architecture ✅
- [x] All API endpoints will validate JWT tokens before processing
- [x] User data isolation enforced at database query level (WHERE user_id = {jwt_user_id})
- [x] JWT secret stored in environment variable (JWT_SECRET)
- [x] Proper HTTP status codes for auth failures (401 Unauthorized, 403 Forbidden)
- [x] Passwords managed by Better Auth with industry-standard hashing

### III. Deterministic Behavior ✅
- [x] All configuration externalized via environment variables (DATABASE_URL, JWT_SECRET, CORS_ORIGINS)
- [x] No hardcoded values differing between environments
- [x] Database operations use SQLModel transactions for consistency
- [x] API responses are deterministic (no random data)

### IV. No Manual Coding ✅
- [x] All code generated via Claude Code agents (fastapi-backend-dev, neon-db-optimizer, auth-security-handler)
- [x] Commits will include co-authorship: `Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>`
- [x] PHR created for this planning session
- [x] Implementation will follow Spec-Driven Development workflow

### V. Clear Separation of Concerns ✅
- [x] Backend communicates with database only via SQLModel ORM
- [x] Authentication handled by Better Auth with JWT tokens
- [x] No shared state between layers (stateless backend)
- [x] API contracts will be documented in `contracts/` directory
- [x] Frontend integration via REST API only (frontend out of scope for this feature)

### VI. RESTful API Conventions ✅
- [x] Resources use plural nouns: `/api/users/{user_id}/tasks`
- [x] HTTP methods match intent: GET (read), POST (create), PUT (update), DELETE (delete), PATCH (partial update)
- [x] Status codes are semantic:
  - 200 OK (successful read/update)
  - 201 Created (task created)
  - 204 No Content (task deleted)
  - 400 Bad Request (validation error)
  - 401 Unauthorized (missing/invalid token)
  - 403 Forbidden (authenticated but accessing other user's data)
  - 404 Not Found (task doesn't exist or doesn't belong to user)
  - 422 Unprocessable Entity (semantic validation error)
  - 500 Internal Server Error (unexpected failure)
  - 503 Service Unavailable (database unreachable)
- [x] Response bodies use consistent JSON structure
- [x] Error responses include human-readable messages

### VII. Task Ownership Enforcement ✅
- [x] Tasks table will have `user_id` foreign key column
- [x] API endpoints extract user ID from verified JWT token
- [x] All database queries filter by user_id (e.g., `SELECT * FROM tasks WHERE user_id = {jwt_user_id}`)
- [x] Attempting to access another user's tasks returns 403 Forbidden
- [x] No admin bypass in initial implementation

**Constitution Compliance Status**: ✅ **ALL GATES PASSED** - No violations, no complexity justification required

## Project Structure

### Documentation (this feature)

```text
specs/002-todo-backend-isolation/
├── spec.md              # Feature specification (already created)
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output - JWT validation patterns, SQLModel best practices
├── data-model.md        # Phase 1 output - Task entity schema and relationships
├── quickstart.md        # Phase 1 output - Local development setup instructions
├── contracts/           # Phase 1 output - OpenAPI schema for API endpoints
│   └── openapi.yaml     # Complete API contract with request/response schemas
├── checklists/          # Quality validation checklists
│   └── requirements.md  # Spec quality checklist (already created)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── main.py                 # FastAPI application entry point, CORS config
│   ├── config.py               # Environment variable loading (DATABASE_URL, JWT_SECRET, etc.)
│   ├── database.py             # Database session management, connection pooling for Neon
│   ├── models/
│   │   ├── __init__.py
│   │   └── task.py             # Task SQLModel with user_id foreign key
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── task.py             # Pydantic request/response schemas (TaskCreate, TaskUpdate, TaskResponse)
│   │   └── error.py            # Standard error response schema
│   ├── routers/
│   │   ├── __init__.py
│   │   └── tasks.py            # Task CRUD endpoints: POST, GET, PUT, DELETE, PATCH
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── jwt_middleware.py  # JWT validation middleware, user ID extraction
│   │   └── dependencies.py    # FastAPI dependency for authenticated user
│   └── utils/
│       ├── __init__.py
│       └── errors.py           # Custom exception handlers
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # pytest fixtures (test database, test client, mock JWT tokens)
│   ├── unit/
│   │   ├── test_jwt_validation.py    # JWT decoding and validation tests
│   │   └── test_task_model.py        # Task model validation tests
│   ├── integration/
│   │   ├── test_task_crud.py         # Full CRUD flow tests with database
│   │   ├── test_user_isolation.py    # Cross-user access prevention tests
│   │   └── test_auth_failures.py     # Token expiration, invalid token tests
│   └── contract/
│       └── test_openapi_compliance.py # Verify API matches OpenAPI schema
├── migrations/                 # Database migration files (if using Alembic)
│   └── versions/
├── requirements.txt            # Python dependencies
├── .env.example                # Template for environment variables
└── README.md                   # Backend setup and running instructions
```

**Structure Decision**: Web application backend only. This feature focuses exclusively on the backend API layer. Frontend integration will be handled in a separate feature. The backend/ directory follows FastAPI best practices with clear separation of models (database), schemas (API contracts), routers (endpoints), and auth (middleware). Tests are organized by type (unit, integration, contract) to support test-driven development and CI/CD integration.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations detected. All design decisions align with constitutional principles:
- Spec-driven development workflow followed
- Security-first with JWT validation on all endpoints
- Stateless backend with deterministic behavior
- Clear separation of concerns (database via ORM, auth via middleware, API via routers)
- RESTful conventions with proper HTTP status codes
- Task ownership enforced at database level

**Complexity Justification**: N/A - No violations to justify
