---
id: 0001
title: Create Task API JWT Spec
stage: spec
date: 2026-02-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: 003-task-api-jwt
branch: 003-task-api-jwt
user: developer
command: /sp.specify
labels: ["spec", "task-api", "jwt", "authentication", "crud"]
links:
  spec: specs/003-task-api-jwt/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-task-api-jwt/spec.md
  - specs/003-task-api-jwt/checklists/requirements.md
tests:
  - Specification quality checklist validation (17/17 passed)
---

## Prompt

/sp.specify — Spec-3: Task API + JWT

Project
Todo Backend – Secure Task CRUD

Focus
- Task CRUD
- JWT authentication
- User data isolation
- Neon PostgreSQL

Requirements
- JWT required on all endpoints
- user_id in JWT must match URL
- Users can only access their own tasks
- Secrets loaded from .env

Auth
- JWT (HS256)
- Secret: BETTER_AUTH_SECRET
- Reject missing/invalid tokens (401/403)

Endpoints
- POST /api/users/{user_id}/tasks
- GET /api/users/{user_id}/tasks
- PUT /api/users/{user_id}/tasks/{task_id}
- DELETE /api/users/{user_id}/tasks/{task_id}

Env vars
- DATABASE_URL
- BETTER_AUTH_SECRET
- LOG_LEVEL=INFO

Success
- Swagger works
- Health check OK
- Full user isolation
- No hardcoded secrets

Out of scope
- Frontend
- OAuth providers
- Role-based access

## Response snapshot

Created feature specification `003-task-api-jwt` with:

**User Stories (4 total)**:
- US1: Create Personal Todo Tasks (P1 - MVP)
- US2: View My Todo Tasks (P1)
- US3: Update My Todo Tasks (P2)
- US4: Delete My Todo Tasks (P3)

**Functional Requirements**: 14 requirements (FR-001 to FR-014) covering authentication, authorization, CRUD operations, validation, and monitoring.

**Success Criteria**: 7 measurable outcomes including performance targets, security guarantees, and operational requirements.

**Key Entities**: Task (with title, description, status, completion, due_date, timestamps) and User (identified by token).

**Scope**: Clear boundaries with 7 out-of-scope items documented.

**Quality Checklist**: 17/17 items passed - ready for `/sp.plan`.

## Outcome

- ✅ Impact: Created comprehensive specification for Task API with JWT authentication
- 🧪 Tests: Quality checklist validation passed (17/17 items)
- 📁 Files: 2 files created (spec.md, checklists/requirements.md)
- 🔁 Next prompts: Run `/sp.plan` to create implementation plan
- 🧠 Reflection: Specification is technology-agnostic and focuses on user value; all requirements are testable

## Evaluation notes (flywheel)

- Failure modes observed: None - all checklist items passed
- Graders run and results (PASS/FAIL): Quality checklist PASS (17/17)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A - proceed to planning
