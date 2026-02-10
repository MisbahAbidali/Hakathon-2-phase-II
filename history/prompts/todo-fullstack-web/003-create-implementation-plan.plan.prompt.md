---
id: 003
title: Create Implementation Plan
stage: plan
date: 2026-02-07
surface: agent
model: claude-sonnet-4-5
feature: todo-fullstack-web
branch: 001-todo-fullstack-web
user: user
command: /sp.plan
labels: ["planning", "architecture", "design", "research", "data-model", "api-contracts", "jwt", "authentication", "neon", "fastapi", "nextjs"]
links:
  spec: specs/001-todo-fullstack-web/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-todo-fullstack-web/plan.md
 - specs/001-todo-fullstack-web/research.md
 - specs/001-todo-fullstack-web/data-model.md
 - specs/001-todo-fullstack-web/quickstart.md
 - specs/001-todo-fullstack-web/contracts/api-spec.yaml
 - specs/001-todo-fullstack-web/contracts/endpoints.md
tests:
 - N/A
---

## Prompt

```text
/sp.plan Todo Full-Stack Web Application

Phase 1: Foundation & Authentication
- Initialize frontend (Next.js) and backend (FastAPI) projects
- Configure Neon Serverless PostgreSQL connection
- Define SQLModel schemas for User and Task
- Configure Better Auth with JWT plugin enabled
- Set shared BETTER_AUTH_SECRET via environment variables
- Implement JWT verification middleware in FastAPI
- Protect all API routes from unauthenticated access

Phase 2: Core Todo Backend
- Implement RESTful API endpoints for tasks:
  - Create task
  - List tasks for authenticated user
  - Retrieve task by ID
  - Update task
  - Delete task
  - Toggle task completion
- Enforce task ownership in every query
- Return correct HTTP status codes and error messages
- Persist all data in Neon PostgreSQL

Phase 3: Frontend Integration & UX
- Build responsive UI for authentication and task management
- Implement signup, signin, and logout flows
- Attach JWT token to all API requests
- Display user-specific tasks only
- Handle loading, empty, and error states
- Verify full end-to-end flow from auth to task operations

Validation & Review
- Confirm all success criteria from sp.specify are met
- Verify no unauthenticated access is possible
- Confirm no user can access another user's data
- Ensure implementation strictly follows specs and plan
```

## Response snapshot

**Phase 0: Research (Completed)**

Created comprehensive `research.md` resolving 7 technical unknowns:
1. Better Auth + FastAPI JWT integration (shared secret pattern)
2. Neon serverless connection pooling (pool_size=5, pre_ping, pool_recycle)
3. SQLModel schema design with foreign keys and indexes
4. FastAPI JWT middleware using dependency injection
5. Next.js App Router + Better Auth integration
6. CORS configuration (development and production)
7. Three-tier testing strategy (unit, integration, E2E)

All NEEDS CLARIFICATION markers resolved. Technology decisions documented with rationale and alternatives.

**Phase 1: Design & Contracts (Completed)**

**1.1 Data Model** (`data-model.md`):
- User entity: id, email (unique, indexed), hashed_password, created_at
- Todo entity: id, title (max 200), description (max 1000), status (enum), user_id (FK, indexed), timestamps
- Relationship: User → Todos (1:N, cascade delete)
- Validation rules from spec (FR-002, FR-003, FR-027, FR-028)
- SQLModel Python schemas with Pydantic request/response models
- Database queries with ownership enforcement (all filter by user_id)

**1.2 API Contracts** (`contracts/api-spec.yaml`, `contracts/endpoints.md`):
- 8 RESTful endpoints defined (2 auth + 6 todo operations)
- OpenAPI 3.0 specification with complete request/response schemas
- HTTP status codes: 200/201/204 (success), 400/422 (validation), 401/403 (auth/authz), 404/500 (errors)
- JWT Bearer authentication documented
- Error response format standardized
- CORS configuration specified

**1.3 Quickstart Guide** (`quickstart.md`):
- Prerequisites (Node 20+, Python 3.11+, Neon account)
- Complete project structure (backend + frontend directories)
- Environment setup instructions with .env templates
- Development workflow (running services, migrations, testing)
- Common issues and solutions
- Useful commands reference

**1.4 Agent Context Update**:
- Executed `.specify/scripts/bash/update-agent-context.sh claude`
- Updated CLAUDE.md with database information

**Implementation Plan** (`plan.md`):
- Summary of multi-user todo web application transformation
- Technical context (languages, dependencies, storage, testing, platforms)
- Constitution check: ALL PASSED (7/7 principles met, all technology constraints satisfied)
- Project structure with complete directory trees (backend, frontend, specs)
- Phase 0 and Phase 1 completion status
- 5 architectural decisions documented (JWT sharing, Neon pooling, data isolation, App Router, password hashing)
- Testing strategy (unit, integration, E2E with coverage goals)
- Risk analysis (3 risks identified with mitigations)
- Deployment considerations (Vercel frontend, containerized backend, Neon production)

**Key Architectural Decisions**:
1. **JWT Token Sharing**: Shared secret approach (Better Auth generates, FastAPI validates independently)
2. **Neon Connection Pooling**: Serverless-optimized (pool_size=5, pre_ping, pool_recycle=300)
3. **Data Isolation**: Multi-layer (DB foreign keys + indexed queries + app ownership checks)
4. **Next.js App Router**: Modern React patterns, future-proof
5. **Password Hashing**: bcrypt via Passlib (cost factor 12, OWASP recommended)

**Constitution Compliance**: ✅ ALL 7 PRINCIPLES MET
- Spec-driven: 37 functional requirements derived from spec.md
- Security-first: JWT validation, password hashing, data isolation at all layers
- Deterministic: Environment variables, stateless backend
- No manual coding: Claude Code + Spec-Kit Plus workflow
- Separation of concerns: Frontend → API → Backend → ORM → Database
- RESTful conventions: Standard HTTP methods, status codes, resource naming
- Task ownership: Foreign keys, indexes, 403 enforcement

## Outcome

- ✅ Impact: Complete implementation plan created with Phase 0 research and Phase 1 design artifacts. All technical unknowns resolved, architecture documented, API contracts defined, developer onboarding guide ready. Zero NEEDS CLARIFICATION markers remain.
- 🧪 Tests: No tests required (planning artifacts). Testing strategy defined in plan.md.
- 📁 Files: Created plan.md (548 lines), research.md (comprehensive), data-model.md (full schemas), quickstart.md (setup guide), contracts/api-spec.yaml (OpenAPI), contracts/endpoints.md (8 endpoints documented)
- 🔁 Next prompts: `/sp.tasks` to generate implementation task list organized by user story and agent responsibility
- 🧠 Reflection: Planning phase successfully bridges specification and implementation. All 37 functional requirements from spec.md mapped to technical architecture. JWT authentication flow fully designed. Data isolation enforced at database (foreign keys, indexes) and application (query filters, 403 responses) layers. Next.js App Router + FastAPI + SQLModel + Neon integration patterns established.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Constitution Check - PASS (7/7 principles, all technology constraints satisfied)
- Prompt variant (if applicable): Standard /sp.plan flow with user-provided phase breakdown
- Next experiment (smallest change to try): During task generation (/sp.tasks), ensure tasks are granular enough for single-session completion while maintaining clear agent assignments (auth, frontend, backend, database). Validate that task dependencies enable parallel execution where possible (e.g., frontend and backend agents working concurrently on independent features).
