# Tasks: Core Todo Backend with User Isolation

**Input**: Design documents from `/specs/002-todo-backend-isolation/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/openapi.yaml

**Tests**: Not included in this feature - focus on implementation and manual testing via Swagger UI

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

Project uses **Web app** structure: `backend/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create backend directory structure per plan.md (backend/app/, backend/tests/, backend/migrations/)
- [X] T002 Initialize Python project with requirements.txt (FastAPI, SQLModel, PyJWT, Pydantic, asyncpg, python-dotenv, uvicorn, pytest, pytest-asyncio, httpx)
- [X] T003 [P] Create .env.example file with required environment variables (DATABASE_URL, BETTER_AUTH_SECRET, CORS_ORIGINS, APP_ENV, LOG_LEVEL) in backend/
- [X] T004 [P] Create .gitignore with Python patterns (__pycache__/, *.pyc, .venv/, venv/, dist/, *.egg-info/, .env, .DS_Store) in backend/
- [X] T005 [P] Create backend/README.md with setup instructions referencing quickstart.md

**Checkpoint**: Basic project structure ready

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 Create backend/app/__init__.py (empty file to make it a package)
- [X] T007 Implement configuration management in backend/app/config.py (load env vars, validate required vars, fail with clear errors if missing)
- [X] T008 Implement database session management in backend/app/database.py (SQLModel engine with NullPool for Neon, init_db function to create tables)
- [X] T009 [P] Create TaskStatus enum in backend/app/models/__init__.py (PENDING, IN_PROGRESS, COMPLETED)
- [X] T010 [P] Implement Task SQLModel in backend/app/models/task.py (id, user_id, title, description, status, is_completed, due_date, created_at, updated_at with all constraints from data-model.md)
- [X] T011 [P] Create Pydantic schemas in backend/app/schemas/__init__.py (empty)
- [X] T012 [P] Implement TaskCreate schema in backend/app/schemas/task.py (title, description, status, due_date with validation)
- [X] T013 [P] Implement TaskUpdate schema in backend/app/schemas/task.py (all optional fields with validation)
- [X] T014 [P] Implement TaskResponse schema in backend/app/schemas/task.py (all task fields for API responses)
- [X] T015 [P] Implement ErrorResponse schema in backend/app/schemas/error.py (error, message, details)
- [X] T016 Create JWT validation dependency in backend/app/auth/dependencies.py (get_current_user_id function using PyJWT, HTTPBearer, extract user_id from token, handle expired/invalid tokens)
- [X] T017 [P] Implement custom exception classes in backend/app/utils/errors.py (UnauthorizedError, ForbiddenError, NotFoundError)
- [X] T018 Create FastAPI app instance in backend/app/main.py (initialize FastAPI, configure CORS with CORS_ORIGINS, register exception handlers, call init_db on startup)
- [X] T019 [P] Create backend/tests/conftest.py with pytest fixtures (test database, test client, mock JWT token generator)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create Personal Todo Tasks (Priority: P1) 🎯 MVP

**Goal**: Authenticated users can create new todo tasks that belong only to them

**Independent Test**: Authenticate a user, send POST request with task details, verify task is created in database with correct user_id association

### Implementation for User Story 1

- [X] T020 [US1] Implement POST /api/users/{user_id}/tasks endpoint in backend/app/routers/tasks.py (create_task function, validate JWT, verify URL user_id matches token user_id, create task in database, return 201 with TaskResponse)
- [X] T021 [US1] Add user_id validation logic in create_task (return 403 if URL user_id != JWT user_id)
- [X] T022 [US1] Add request validation for TaskCreate schema (title required, max lengths, return 400 on validation errors)
- [X] T023 [US1] Register tasks router in backend/app/main.py (app.include_router with /api prefix)
- [X] T024 [US1] Test create endpoint manually via Swagger UI at http://localhost:8000/docs (verify 201 response, verify 400 for missing title, verify 401 without token, verify 403 for mismatched user_id)

**Checkpoint**: User Story 1 complete - users can create personal tasks

---

## Phase 4: User Story 2 - View My Todo Tasks (Priority: P1)

**Goal**: Authenticated users can retrieve all their todo tasks, verifying user isolation

**Independent Test**: Authenticate multiple users, have each create tasks, verify GET requests only return tasks belonging to the authenticated user

### Implementation for User Story 2

- [X] T025 [US2] Implement GET /api/users/{user_id}/tasks endpoint in backend/app/routers/tasks.py (list_tasks function, validate JWT, verify URL user_id matches token user_id, filter tasks by user_id, return 200 with list of TaskResponse)
- [X] T026 [US2] Add user_id validation logic in list_tasks (return 403 if URL user_id != JWT user_id)
- [X] T027 [US2] Add database query with user_id filter (db.query(Task).filter(Task.user_id == authenticated_user_id).all())
- [X] T028 [US2] Implement GET /api/users/{user_id}/tasks/{task_id} endpoint in backend/app/routers/tasks.py (get_task function, validate JWT, verify URL user_id matches token user_id, query task by id AND user_id, return 200 with TaskResponse or 404 if not found)
- [X] T029 [US2] Add ownership verification in get_task (return 404 if task doesn't exist or doesn't belong to user, don't reveal existence)
- [X] T030 [US2] Test list and get endpoints manually via Swagger UI (create tasks for multiple users, verify user A only sees their tasks, verify user A gets 404 for user B's task)

**Checkpoint**: User Story 2 complete - users can view their tasks with isolation enforced

---

## Phase 5: User Story 3 - Update My Todo Tasks (Priority: P2)

**Goal**: Authenticated users can update their existing tasks (title, description, status, completion state)

**Independent Test**: Authenticate a user, create a task, update its properties, verify changes persist while ensuring user cannot update other users' tasks

### Implementation for User Story 3

- [X] T031 [US3] Implement PUT /api/users/{user_id}/tasks/{task_id} endpoint in backend/app/routers/tasks.py (update_task function, validate JWT, verify URL user_id matches token user_id, query task by id AND user_id, update fields from TaskUpdate schema, update updated_at timestamp, return 200 with TaskResponse or 404 if not found)
- [X] T032 [US3] Add ownership verification in update_task (return 404 if task doesn't exist or doesn't belong to user)
- [X] T033 [US3] Add request validation for TaskUpdate schema (optional fields, max lengths, return 400 on validation errors)
- [X] T034 [US3] Add logic to sync is_completed with status field (if status changes to COMPLETED, set is_completed=True, if status changes away from COMPLETED, set is_completed=False)
- [X] T035 [US3] Implement PATCH /api/users/{user_id}/tasks/{task_id}/complete endpoint in backend/app/routers/tasks.py (toggle_complete function, validate JWT, verify URL user_id matches token user_id, query task, toggle is_completed and status, return 200 with TaskResponse or 404 if not found)
- [X] T036 [US3] Test update and toggle endpoints manually via Swagger UI (create task, update fields, verify changes persist, verify status/is_completed sync, verify user A cannot update user B's task)

**Checkpoint**: User Story 3 complete - users can update and toggle completion of their tasks

---

## Phase 6: User Story 4 - Delete My Todo Tasks (Priority: P3)

**Goal**: Authenticated users can permanently delete tasks they no longer need

**Independent Test**: Authenticate a user, create a task, delete it, verify it no longer appears in user's task list and cannot be retrieved, verify user cannot delete other users' tasks

### Implementation for User Story 4

- [X] T037 [US4] Implement DELETE /api/users/{user_id}/tasks/{task_id} endpoint in backend/app/routers/tasks.py (delete_task function, validate JWT, verify URL user_id matches token user_id, query task by id AND user_id, delete from database, return 204 No Content or 404 if not found)
- [X] T038 [US4] Add ownership verification in delete_task (return 404 if task doesn't exist or doesn't belong to user)
- [X] T039 [US4] Test delete endpoint manually via Swagger UI (create task, delete it, verify 204 response, verify task no longer in list, verify GET returns 404, verify user A cannot delete user B's task)

**Checkpoint**: All user stories (US1-US4) complete - full CRUD operations functional with user isolation

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T040 [P] Add comprehensive error handling in main.py (exception handlers for HTTPException, validation errors, database errors)
- [X] T041 [P] Add logging throughout application (auth failures, database operations, request/response logging)
- [X] T042 [P] Add health check endpoint GET /health in backend/app/main.py (return {"status": "healthy"})
- [X] T043 [P] Verify OpenAPI schema generation at http://localhost:8000/openapi.json matches contracts/openapi.yaml
- [X] T044 [P] Run manual end-to-end test following quickstart.md scenarios (create user A and B, test full CRUD for both, verify isolation)
- [X] T045 [P] Update backend/README.md with API endpoint documentation referencing /docs
- [X] T046 [P] Verify .env.example is complete and accurate
- [X] T047 [P] Verify all error codes match specification (200, 201, 204, 400, 401, 403, 404, 422, 500, 503)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User Story 1 (P1 - Create Tasks): Can start after Foundational
  - User Story 2 (P1 - View Tasks): Can start after Foundational (independent of US1 but logically follows)
  - User Story 3 (P2 - Update Tasks): Can start after Foundational (depends on US1 and US2 for testing but technically independent)
  - User Story 4 (P3 - Delete Tasks): Can start after Foundational (depends on US1 for testing but technically independent)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (Create)**: No dependencies on other stories - can start after Foundational phase
- **User Story 2 (View)**: No dependencies on other stories - can start after Foundational phase (parallel with US1)
- **User Story 3 (Update)**: No dependencies on other stories - can start after Foundational phase (parallel with US1/US2)
- **User Story 4 (Delete)**: No dependencies on other stories - can start after Foundational phase (parallel with US1/US2/US3)

**Note**: While user stories are technically independent, logical testing flow is: Create → View → Update → Delete

### Within Each Phase

- Setup tasks marked [P] can run in parallel
- Foundational tasks marked [P] can run in parallel
- Polish tasks marked [P] can run in parallel
- User story implementation tasks within a phase must run sequentially (task dependencies)

### Parallel Opportunities

- **Setup Phase**: T003, T004, T005 can run in parallel
- **Foundational Phase**: T009, T010, T011, T012, T013, T014, T015, T017, T019 can run in parallel after T006, T007, T008 complete
- **User Stories**: Once Foundational phase completes, all 4 user stories can be worked on in parallel by different developers
- **Polish Phase**: All tasks marked [P] (T040-T047) can run in parallel

---

## Parallel Example: Foundational Phase

After T006, T007, T008 complete, these can run in parallel:

```bash
# Developer 1: Models and Schemas
T009 - TaskStatus enum
T010 - Task SQLModel
T012 - TaskCreate schema
T013 - TaskUpdate schema
T014 - TaskResponse schema
T015 - ErrorResponse schema

# Developer 2: Auth and Utils
T016 - JWT validation dependency
T017 - Exception classes
T019 - Test fixtures

# Developer 3: FastAPI Setup
T018 - Main app with CORS and exception handlers
```

---

## Implementation Strategy

### MVP Scope (Minimum Viable Product)

**Phase 1 (Setup) + Phase 2 (Foundational) + Phase 3 (User Story 1)**

Delivers: Basic task creation with JWT authentication and user isolation

### Incremental Delivery

1. **MVP**: Setup + Foundational + US1 (Create Tasks)
2. **Iteration 1**: Add US2 (View Tasks) - Now users can create and view
3. **Iteration 2**: Add US3 (Update Tasks) - Full task lifecycle management
4. **Iteration 3**: Add US4 (Delete Tasks) - Complete CRUD operations
5. **Final**: Polish phase for production readiness

### Task Execution Guidelines

1. **Sequential within phase**: Complete tasks in order within each phase
2. **Parallel across phases**: After Foundational, all user stories can proceed in parallel
3. **Validation checkpoints**: Test each user story independently before proceeding
4. **Manual testing**: Use Swagger UI at http://localhost:8000/docs for all endpoint testing
5. **Environment setup**: Ensure .env file is created manually from .env.example before running

### Agent Assignment

- **Database Agent (neon-db-optimizer)**: T008 (database session management), T010 (Task SQLModel)
- **Auth Agent (auth-security-handler)**: T016 (JWT validation dependency)
- **Backend Agent (fastapi-backend-dev)**: All router/endpoint tasks (T020-T039), T018 (FastAPI app setup)
- **General Agent**: Setup tasks (T001-T005), Schema tasks (T012-T015), Polish tasks (T040-T047)

---

## Summary

- **Total Tasks**: 47 tasks
- **Setup Phase**: 5 tasks
- **Foundational Phase**: 14 tasks (blocking prerequisite for all user stories)
- **User Story 1 (P1 - Create)**: 5 tasks
- **User Story 2 (P1 - View)**: 6 tasks
- **User Story 3 (P2 - Update)**: 6 tasks
- **User Story 4 (P3 - Delete)**: 3 tasks
- **Polish Phase**: 8 tasks
- **Parallel Opportunities**: 15 tasks can run in parallel (marked with [P])
- **MVP Scope**: 24 tasks (Setup + Foundational + US1)
- **Independent Testing**: Each user story has defined independent test criteria

**Ready for implementation via `/sp.implement`**
