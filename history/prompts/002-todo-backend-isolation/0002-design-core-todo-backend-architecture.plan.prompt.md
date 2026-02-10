---
id: 0002
title: Design Core Todo Backend Architecture
stage: plan
date: 2026-02-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: 002-todo-backend-isolation
branch: 002-todo-backend-isolation
user: HASSAN COMPUTER
command: /sp.plan
labels: ["planning", "architecture", "backend", "fastapi", "jwt-auth", "sqlmodel", "postgresql", "api-design"]
links:
  spec: specs/002-todo-backend-isolation/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/002-todo-backend-isolation/plan.md
 - specs/002-todo-backend-isolation/research.md
 - specs/002-todo-backend-isolation/data-model.md
 - specs/002-todo-backend-isolation/contracts/openapi.yaml
 - specs/002-todo-backend-isolation/quickstart.md
 - CLAUDE.md (updated agent context)
tests:
 - Constitution check (all gates passed)
---

## Prompt

/sp.plan Core Todo Backend Implementation

API Foundation
- Define Task SQLModel with user_id ownership field
- Configure database session management
- Ensure all queries are scoped to authenticated user

Authentication Enforcement
- Extract user identity from verified JWT token
- Reject requests where URL user_id does not match token user_id
- Return 401 for missing or invalid tokens
- Return 403 for unauthorized access attempts

REST API Endpoints
- POST /api/{user_id}/tasks
  - Create a new task for authenticated user
- GET /api/{user_id}/tasks
  - List all tasks belonging to user
- GET /api/{user_id}/tasks/{id}
  - Retrieve task if owned by user
- PUT /api/{user_id}/tasks/{id}
  - Update task fields
- DELETE /api/{user_id}/tasks/{id}
  - Delete task owned by user
- PATCH /api/{user_id}/tasks/{id}/complete
  - Toggle task completion status

Error Handling
- 401 Unauthorized: missing or invalid JWT
- 403 Forbidden: user accessing another user's data
- 404 Not Found: task does not exist
- 422 Validation Error: invalid input

Validation & Review
- Confirm task isolation across multiple users
- Verify database persistence
- Ensure all endpoints match sp.specify
- Validate stateless backend behavior

## Response snapshot

**Phase 0: Research Completed**

Investigated and resolved 5 key technical decisions:
1. **JWT Validation**: FastAPI dependency with PyJWT for centralized auth
2. **Database Configuration**: SQLModel + asyncpg + NullPool for serverless optimization
3. **User Isolation**: Defense-in-depth with dependency + database-level filtering
4. **Error Handling**: Standardized schema with semantic HTTP status codes
5. **Testing Strategy**: pytest + httpx + fixtures for automated testing

**Phase 1: Design & Contracts Completed**

Created comprehensive design artifacts:
- **data-model.md**: Task entity with SQLModel definition, 9 fields, validation rules, state transitions, Pydantic schemas (TaskCreate, TaskUpdate, TaskResponse)
- **contracts/openapi.yaml**: Complete OpenAPI 3.1 specification with 6 endpoints (5 CRUD + 1 toggle completion), JWT security scheme, request/response schemas, error responses
- **quickstart.md**: Developer guide with environment setup, testing instructions, troubleshooting, common issues

**Constitution Check**: All 7 principles passed (spec-driven, security-first, deterministic, no manual coding, separation of concerns, RESTful conventions, task ownership enforcement)

**Project Structure**: Web application backend with FastAPI following best practices:
- backend/app/ (main.py, config.py, database.py, models/, schemas/, routers/, auth/, utils/)
- backend/tests/ (unit/, integration/, contract/)
- Clear separation: models (DB), schemas (API), routers (endpoints), auth (middleware)

**Agent Context Updated**: CLAUDE.md updated with Python 3.11+, FastAPI, SQLModel, PyJWT, Pydantic, asyncpg, Neon PostgreSQL

## Outcome

- ✅ Impact: Complete technical architecture for JWT-authenticated RESTful Todo backend with database-level user isolation
- 🧪 Tests: Constitution compliance verified (all 7 gates passed), testing strategy defined (unit/integration/contract tests with pytest)
- 📁 Files: 5 planning artifacts created (plan.md, research.md, data-model.md, openapi.yaml, quickstart.md) + agent context updated
- 🔁 Next prompts: `/sp.tasks` to generate implementation tasks, then `/sp.implement` to execute via specialized agents
- 🧠 Reflection: Planning phase comprehensively addressed all technical unknowns through research, designed secure multi-tenant data model with defense-in-depth isolation, created production-ready API contract, and documented setup for rapid development start. No architectural debt or constitution violations. Ready for task generation and implementation.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Constitution Check - PASS (all 7 principles compliant)
- Prompt variant (if applicable): Standard /sp.plan workflow with user-provided endpoint structure
- Next experiment (smallest change to try): None needed - planning complete and ready for task generation
