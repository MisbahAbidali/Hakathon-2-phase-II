---
id: 0003
title: Generate Task Breakdown
stage: tasks
date: 2026-02-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: 003-task-api-jwt
branch: 003-task-api-jwt
user: developer
command: /sp.tasks
labels: ["tasks", "breakdown", "jwt", "crud", "user-stories"]
links:
  spec: specs/003-task-api-jwt/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-task-api-jwt/tasks.md
tests:
  - Task format validation (all 47 tasks follow checklist format)
---

## Prompt

/sp.tasks — Spec-3: Task API + JWT

### Setup & Configuration
1. Create `.env.example` with required variables
2. Load `.env` using `python-dotenv`
3. Validate `DATABASE_URL` and `BETTER_AUTH_SECRET` at startup
4. Fail fast with clear error messages if config is missing

### Database Layer
5. Define `Task` SQLModel with id, title, description, completed, user_id, timestamps
6. Configure Neon PostgreSQL connection
7. Implement `init_db()` to create tables
8. Verify database connection on app startup

### Authentication
9. Create JWT verification dependency
10. Decode JWT using HS256 and shared secret
11. Extract `user_id` from token
12. Reject missing or invalid tokens

## Response snapshot

Generated comprehensive task breakdown with 47 tasks organized by user story:

**Phase Summary**:
- Phase 1 (Setup): 5 tasks - Project structure, requirements, .env.example, .gitignore, README
- Phase 2 (Foundational): 14 tasks - Config, database, models, schemas, auth dependency, errors
- Phase 3 (US1 - Create): 5 tasks - POST endpoint with validation and user_id matching
- Phase 4 (US2 - View): 6 tasks - GET list and single task with user isolation
- Phase 5 (US3 - Update): 6 tasks - PUT and PATCH endpoints with status sync
- Phase 6 (US4 - Delete): 3 tasks - DELETE endpoint with ownership verification
- Phase 7 (Polish): 8 tasks - Error handling, logging, health check, documentation

**Key Features**:
- All tasks follow strict checklist format: `- [ ] T### [P?] [US#?] Description with file path`
- 15 tasks marked parallelizable [P]
- Each user story independently testable
- MVP scope: 24 tasks (Setup + Foundational + US1)

## Outcome

- ✅ Impact: Complete task breakdown ready for `/sp.implement`
- 🧪 Tests: Format validation passed - all 47 tasks follow checklist format
- 📁 Files: 1 file created (tasks.md)
- 🔁 Next prompts: Run `/sp.implement` to execute tasks
- 🧠 Reflection: Tasks align with user input and map directly to spec user stories

## Evaluation notes (flywheel)

- Failure modes observed: None - all tasks properly formatted
- Graders run and results (PASS/FAIL): Format validation PASS (47/47 tasks)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to implementation
