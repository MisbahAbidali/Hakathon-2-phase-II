---
id: 0002
title: Create Implementation Plan
stage: plan
date: 2026-02-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: 003-task-api-jwt
branch: 003-task-api-jwt
user: developer
command: /sp.plan
labels: ["plan", "architecture", "jwt", "fastapi", "neon"]
links:
  spec: specs/003-task-api-jwt/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-task-api-jwt/plan.md
  - specs/003-task-api-jwt/research.md
  - specs/003-task-api-jwt/data-model.md
  - specs/003-task-api-jwt/quickstart.md
  - specs/003-task-api-jwt/contracts/openapi.yaml
tests:
  - Constitution check passed (7/7 gates)
---

## Prompt

/sp.plan — Spec-3 Execution Plan

Config & Env
- Load .env using python-dotenv
- Validate DATABASE_URL, BETTER_AUTH_SECRET at startup
- Add .env.example

Database
- Define Task model with user_id
- Initialize Neon PostgreSQL via SQLModel
- Auto-create tables on startup

Auth Layer
- Implement JWT verification dependency
- Decode token using BETTER_AUTH_SECRET
- Extract user_id from token

Authorization
- Enforce user_id match (JWT vs URL)
- Block cross-user access (403)

Task API
- Implement CRUD endpoints
- Filter all queries by user_id
- Handle 401 / 403 / 404 properly

App Wiring
- Register task router in main.py
- Add health check endpoint

Testing
- Verify via Swagger UI
- Test JWT-protected endpoints
- Confirm user isolation

Done Criteria
- API runs without config errors
- Tasks isolated per user
- Secrets not committed

## Response snapshot

Created implementation plan with all Phase 0 and Phase 1 artifacts:

**Plan (plan.md)**:
- Technical Context: Python 3.11+, FastAPI, SQLModel, Neon PostgreSQL
- Constitution Check: All 7 gates passed
- Project Structure: Backend-only with auth/models/schemas/routers/utils
- 7 Implementation Phases defined

**Research (research.md)**:
- JWT Validation: FastAPI dependency with PyJWT
- SQLModel + Neon: NullPool for serverless
- User Isolation: Two-level defense (URL + DB filtering)
- Error Handling: Standardized HTTP status codes

**Data Model (data-model.md)**:
- Task entity with 9 fields
- TaskStatus enum (pending, in_progress, completed)
- Pydantic schemas (TaskCreate, TaskUpdate, TaskResponse)

**Contracts (contracts/openapi.yaml)**:
- 6 API endpoints defined
- Request/response schemas
- Error response definitions

**Quickstart (quickstart.md)**:
- Setup instructions
- Environment variable reference
- curl examples for testing

## Outcome

- ✅ Impact: Complete implementation plan with all Phase 0/1 artifacts generated
- 🧪 Tests: Constitution check passed (7/7 gates)
- 📁 Files: 5 files created (plan.md, research.md, data-model.md, quickstart.md, openapi.yaml)
- 🔁 Next prompts: Run `/sp.tasks` to generate task breakdown, then `/sp.implement`
- 🧠 Reflection: Plan aligns with existing implementation in backend/ directory

## Evaluation notes (flywheel)

- Failure modes observed: None - all constitution gates passed
- Graders run and results (PASS/FAIL): Constitution PASS (7/7)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to task generation
