---
id: 001
title: Create Project Constitution
stage: constitution
date: 2026-02-07
surface: agent
model: claude-sonnet-4-5
feature: none
branch: master
user: user
command: /sp.constitution
labels: ["constitution", "governance", "principles", "security", "spec-driven"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - N/A
---

## Prompt

```text
/sp.constitution

Project: Multi-user Todo Full-Stack Web Application

Core principles:
- Spec-driven development (all implementation derived strictly from specs)
- Security-first architecture (authentication, authorization, data isolation)
- Deterministic behavior (same input → same output across environments)
- No manual coding (all code generated via Claude Code and Spec-Kit Plus)
- Clear separation of concerns (frontend, backend, database, auth)

Key standards:
- All features must map directly to written specifications
- All API endpoints must follow RESTful conventions
- Authentication must use JWT-based verification
- Task ownership must be enforced at every API operation
- Frontend and backend must share no session state
- Errors must return proper HTTP status codes (401, 403, 404, 422, 500)

Constraints:
- Technology stack:
  - Frontend: Next.js 16+ (App Router)
  - Backend: Python FastAPI
  - ORM: SQLModel
  - Database: Neon Serverless PostgreSQL
  - Authentication: Better Auth (JWT enabled)
- Database must be persistent and serverless
- Backend must remain stateless
- JWT secret must be shared via environment variables only
- No direct database access from frontend

Security requirements:
- All API routes require a valid JWT token
- Requests without token return 401 Unauthorized
- Users can only access and modify their own tasks
- JWT tokens must support expiration
- No hardcoded secrets in codebase

Success criteria:
- All 5 basic Todo features implemented as a web application
- Secure signup and signin flow working end-to-end
- JWT verified correctly by FastAPI backend
- Each user sees only their own tasks
- Frontend, backend, and database fully integrated
- Project passes functional, security, and spec-compliance review
```

## Response snapshot

Created constitution v1.0.0 with 7 core principles:

1. **Spec-Driven Development (NON-NEGOTIABLE)**: All implementation must derive from written specifications with full traceability
2. **Security-First Architecture**: Authentication, authorization, and data isolation enforced at every layer
3. **Deterministic Behavior**: Same input produces same output across all environments
4. **No Manual Coding**: All code generated via Claude Code and Spec-Kit Plus with PHR audit trail
5. **Clear Separation of Concerns**: Frontend, backend, database, and auth layers remain independent
6. **RESTful API Conventions**: Standard HTTP methods, status codes, and resource naming
7. **Task Ownership Enforcement**: Users can only access their own data, verified at API layer

Additional sections defined:
- **Technology Stack Constraints**: Mandatory technologies (Next.js 16+, FastAPI, SQLModel, Neon PostgreSQL, Better Auth)
- **Security Requirements**: JWT token validation flow, data isolation, secret management
- **Development Standards**: Agentic dev workflow (specify → plan → tasks → implement), agent delegation, code quality requirements
- **Governance**: Amendment process, semantic versioning, compliance review

Constitution file written to `.specify/memory/constitution.md` with sync impact report documenting version 1.0.0 ratification.

## Outcome

- ✅ Impact: Established foundational governance document defining all project principles, technology constraints, security requirements, and development standards for the multi-user todo application
- 🧪 Tests: No tests required (documentation artifact)
- 📁 Files: Created `.specify/memory/constitution.md` (273 lines) with complete constitution v1.0.0
- 🔁 Next prompts: `/sp.specify` to create feature specification following spec-driven principle, or begin implementing first feature
- 🧠 Reflection: Constitution provides clear, testable principles with explicit enforcement mechanisms. All templates verified for alignment. Agent delegation model clearly defined.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Manual review - PASS (all placeholders filled, principles testable, templates aligned)
- Prompt variant (if applicable): Standard /sp.constitution flow
- Next experiment (smallest change to try): Validate constitution enforcement during first feature implementation to ensure principles are practical and measurable
