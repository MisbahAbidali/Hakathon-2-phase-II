---
description: "Task list for Todo Full-Stack Web Application implementation"
---

# Tasks: Todo Full-Stack Web Application

**Input**: Design documents from `/specs/001-todo-fullstack-web/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: Tests are OPTIONAL for this feature - not explicitly requested in specification. Tasks focus on implementation only.

**Organization**: Tasks are grouped by user story (P1-P6) to enable independent implementation and testing of each story.

## Format: `- [ ] [ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/app/`, `frontend/app/`
- Tasks shown below use this structure per plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and environment configuration

- [ ] T001 Create backend directory structure: `backend/app/{models,schemas,routers,auth}/`, `backend/tests/`, `backend/migrations/`
- [ ] T002 Create frontend directory structure: `frontend/app/{auth,dashboard}/`, `frontend/components/`, `frontend/lib/`
- [ ] T003 [P] Initialize backend Python project with `backend/requirements.txt` (FastAPI, SQLModel, PyJWT, Passlib, Uvicorn, Alembic, pytest)
- [ ] T004 [P] Initialize frontend Next.js project with `frontend/package.json` (Next.js 16+, Better Auth, TypeScript, React)
- [ ] T005 [P] Create backend environment template `backend/.env.example` with DATABASE_URL, JWT_SECRET, CORS_ORIGINS
- [ ] T006 [P] Create frontend environment template `frontend/.env.local.example` with NEXT_PUBLIC_API_URL, BETTER_AUTH_SECRET
- [ ] T007 Create backend `.gitignore` (venv/, .env, __pycache__, *.pyc)
- [ ] T008 Create frontend `.gitignore` (.next/, node_modules/, .env.local)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure required by all user stories

### Database & Configuration

- [ ] T009 Implement backend configuration in `backend/app/config.py` (load DATABASE_URL, JWT_SECRET, CORS_ORIGINS from environment)
- [ ] T010 Implement database connection in `backend/app/database.py` (SQLModel engine with Neon-optimized pooling: pool_size=5, pre_ping=True, pool_recycle=300)
- [ ] T011 Create database session dependency in `backend/app/database.py` (get_session generator for FastAPI dependency injection)
- [ ] T012 Initialize Alembic for migrations in `backend/migrations/` (alembic init, configure env.py with SQLModel metadata)

### Core Models (Shared)

- [ ] T013 [P] Create User model in `backend/app/models/user.py` (SQLModel: id, email unique indexed, hashed_password, created_at)
- [ ] T014 [P] Create Todo model in `backend/app/models/todo.py` (SQLModel: id, title max 200, description max 1000, status enum, user_id FK indexed, timestamps)
- [ ] T015 [P] Create models __init__.py in `backend/app/models/__init__.py` (export User, Todo)

### Authentication Utilities

- [ ] T016 [P] Implement password hashing in `backend/app/auth/password.py` (hash_password, verify_password using Passlib bcrypt cost 12)
- [ ] T017 [P] Implement JWT utilities in `backend/app/auth/jwt.py` (create_access_token, get_current_user dependency with PyJWT validation)
- [ ] T018 [P] Create auth __init__.py in `backend/app/auth/__init__.py` (export password and JWT utilities)

### FastAPI Application

- [ ] T019 Create FastAPI app in `backend/app/main.py` (initialize FastAPI, configure CORS middleware with origins from config)
- [ ] T020 Create database migration in `backend/migrations/versions/001_create_users_todos.py` (Alembic: CREATE TABLE users, CREATE TABLE todos with foreign key and indexes)
- [ ] T021 Apply database migrations (run `alembic upgrade head` to create tables in Neon database)

### Frontend Core Setup

- [ ] T022 [P] Create API client in `frontend/lib/api.ts` (fetch wrapper with JWT token injection from Better Auth, base URL from env)
- [ ] T023 [P] Create TypeScript types in `frontend/lib/types.ts` (User, Todo, AuthResponse matching backend Pydantic schemas)
- [ ] T024 Create root layout in `frontend/app/layout.tsx` (HTML structure, metadata, font configuration)
- [ ] T025 Create home page in `frontend/app/page.tsx` (redirect to /auth/signin if not authenticated, or /dashboard if authenticated)

---

## Phase 3: User Story 1 - User Registration and Authentication (Priority: P1)

**Story Goal**: Enable users to create accounts and sign in with JWT-based authentication

**Independent Test**: Create account → Sign in → Receive JWT token → Token accepted by backend

**Why First**: Authentication is the foundation for all other features. No other user story can function without secure user accounts and authentication.

### Backend - Auth Schemas

- [ ] T026 [P] [US1] Create SignupRequest schema in `backend/app/schemas/auth.py` (Pydantic: email EmailStr, password min 8 with validation for uppercase/lowercase/digit)
- [ ] T027 [P] [US1] Create SigninRequest schema in `backend/app/schemas/auth.py` (Pydantic: email EmailStr, password string)
- [ ] T028 [P] [US1] Create AuthResponse schema in `backend/app/schemas/auth.py` (Pydantic: token string, user_id int, email string, expires_in int)
- [ ] T029 [US1] Create schemas __init__.py in `backend/app/schemas/__init__.py` (export auth and todo schemas)

### Backend - Auth Endpoints

- [ ] T030 [US1] Implement POST /api/auth/signup in `backend/app/routers/auth.py` (validate email/password, check email uniqueness, hash password, create user, return JWT token - FR-001 through FR-007)
- [ ] T031 [US1] Implement POST /api/auth/signin in `backend/app/routers/auth.py` (validate credentials, verify password, return JWT token - FR-006, FR-007, FR-008)
- [ ] T032 [US1] Create routers __init__.py in `backend/app/routers/__init__.py` (export auth and todos routers)
- [ ] T033 [US1] Register auth router in `backend/app/main.py` (app.include_router for /api/auth)

### Frontend - Auth Configuration

- [ ] T034 [P] [US1] Configure Better Auth client in `frontend/lib/auth.ts` (createAuthClient with JWT plugin, base URL from env, shared secret)
- [ ] T035 [US1] Create signup page in `frontend/app/auth/signup/page.tsx` (form: email, password with validation, call Better Auth signUp, redirect to signin on success - acceptance scenario 1)
- [ ] T036 [US1] Create signin page in `frontend/app/auth/signin/page.tsx` (form: email, password, call Better Auth signIn, store JWT, redirect to dashboard on success - acceptance scenario 2)
- [ ] T037 [US1] Handle signin errors in `frontend/app/auth/signin/page.tsx` (display "Invalid email or password" for failed authentication - acceptance scenario 3)
- [ ] T038 [US1] Handle signup errors in `frontend/app/auth/signup/page.tsx` (display "Email already registered" for duplicate emails - acceptance scenario 4)

**US1 Completion Check**: ✅ User can signup → signin → receive JWT token → token validated by backend

---

## Phase 4: User Story 2 - Create and View Todos (Priority: P2)

**Story Goal**: Authenticated users can create new todos and view their personal todo list with strict data isolation

**Independent Test**: Sign in → Create todo → See in list → Refresh page → Todo persists → Other user's todos not visible

**Depends On**: US1 (authentication required to create/view todos)

### Backend - Todo Schemas

- [ ] T039 [P] [US2] Create TodoCreate schema in `backend/app/schemas/todo.py` (Pydantic: title 1-200 chars required, description 0-1000 chars optional)
- [ ] T040 [P] [US2] Create TodoResponse schema in `backend/app/schemas/todo.py` (Pydantic: id, title, description nullable, status, user_id, created_at, updated_at - with from_attributes=True)
- [ ] T041 [US2] Update schemas __init__.py in `backend/app/schemas/__init__.py` (add todo schema exports)

### Backend - Todo Endpoints (Create & List)

- [ ] T042 [US2] Implement POST /api/todos in `backend/app/routers/todos.py` (validate title/description, set user_id from JWT, set status=pending, create todo, return 201 - FR-014, FR-015, FR-016, FR-017)
- [ ] T043 [US2] Implement GET /api/todos in `backend/app/routers/todos.py` (filter by user_id from JWT, order by created_at DESC, return todos - FR-018, FR-019, FR-020)
- [ ] T044 [US2] Add ownership enforcement to GET /api/todos in `backend/app/routers/todos.py` (query: WHERE user_id = authenticated_user_id - acceptance scenario 3)
- [ ] T045 [US2] Register todos router in `backend/app/main.py` (app.include_router for /api/todos with get_current_user dependency)

### Frontend - Dashboard UI (Create & View)

- [ ] T046 [US2] Create dashboard layout in `frontend/app/dashboard/layout.tsx` (protected route: check JWT, redirect to signin if missing - acceptance scenario 4)
- [ ] T047 [US2] Create Navbar component in `frontend/components/Navbar.tsx` (app title, logout button placeholder for US6)
- [ ] T048 [US2] Create TodoForm component in `frontend/components/TodoForm.tsx` (inputs: title required, description optional, "Add Todo" button, call POST /api/todos - acceptance scenario 1)
- [ ] T049 [US2] Create TodoList component in `frontend/components/TodoList.tsx` (fetch from GET /api/todos, display todos newest first, handle empty state - acceptance scenario 2)
- [ ] T050 [US2] Create TodoItem component in `frontend/components/TodoItem.tsx` (display title, description, status, placeholder actions for US3-US5)
- [ ] T051 [US2] Create dashboard page in `frontend/app/dashboard/page.tsx` (render Navbar, TodoForm, TodoList, handle loading/error states)

**US2 Completion Check**: ✅ User can create todos → see in list → todos persist → data isolation enforced

---

## Phase 5: User Story 3 - Update Todo Status (Priority: P3)

**Story Goal**: Users can toggle todos between pending and complete status

**Independent Test**: Sign in → Create todo → Toggle to complete → UI updates → Refresh page → Status persists

**Depends On**: US2 (need existing todos to toggle status)

### Backend - Status Toggle

- [ ] T052 [US3] Implement POST /api/todos/{id}/toggle in `backend/app/routers/todos.py` (get todo with user_id filter, toggle status pending↔complete, update updated_at, return 200 - FR-021, acceptance scenarios 1-2)
- [ ] T053 [US3] Add ownership check to toggle endpoint in `backend/app/routers/todos.py` (return 403 if todo.user_id != authenticated_user_id - acceptance scenario 4)

### Frontend - Status Toggle UI

- [ ] T054 [US3] Add toggle functionality to TodoItem component in `frontend/components/TodoItem.tsx` (checkbox/button calls POST /api/todos/{id}/toggle, update UI on success - acceptance scenarios 1-2)
- [ ] T055 [US3] Add visual status indicator to TodoItem component in `frontend/components/TodoItem.tsx` (strikethrough text for complete status, normal for pending - acceptance scenario 1)
- [ ] T056 [US3] Handle toggle persistence in dashboard page `frontend/app/dashboard/page.tsx` (refetch todos after toggle to show updated status - acceptance scenario 3)

**US3 Completion Check**: ✅ User can toggle todo status → UI updates immediately → status persists across refreshes

---

## Phase 6: User Story 4 - Edit Todo Details (Priority: P4)

**Story Goal**: Users can edit title and description of existing todos

**Independent Test**: Sign in → Create todo → Click edit → Modify title/description → Save → Changes persist

**Depends On**: US2 (need existing todos to edit)

### Backend - Update Endpoint

- [ ] T057 [P] [US4] Create TodoUpdate schema in `backend/app/schemas/todo.py` (Pydantic: title optional 1-200 chars, description optional 0-1000 chars, status optional enum - all fields optional for partial update)
- [ ] T058 [US4] Implement PATCH /api/todos/{id} in `backend/app/routers/todos.py` (get todo with user_id filter, apply partial updates, update updated_at, return 200 - FR-021, FR-022)
- [ ] T059 [US4] Add ownership check to PATCH endpoint in `backend/app/routers/todos.py` (return 403 if todo.user_id != authenticated_user_id - acceptance scenario 4)

### Frontend - Edit UI

- [ ] T060 [US4] Add edit mode state to TodoItem component in `frontend/components/TodoItem.tsx` (toggle between view/edit modes, "Edit" button - acceptance scenario 1)
- [ ] T061 [US4] Add edit form to TodoItem component in `frontend/components/TodoItem.tsx` (pre-filled inputs for title/description, "Save" and "Cancel" buttons - acceptance scenario 1)
- [ ] T062 [US4] Implement save functionality in TodoItem component `frontend/components/TodoItem.tsx` (call PATCH /api/todos/{id}, update UI, close edit form - acceptance scenario 2)
- [ ] T063 [US4] Implement cancel functionality in TodoItem component `frontend/components/TodoItem.tsx` (discard changes, close edit form, restore original values - acceptance scenario 3)

**US4 Completion Check**: ✅ User can edit todo → save changes → changes persist → cancel discards edits

---

## Phase 7: User Story 5 - Delete Todos (Priority: P5)

**Story Goal**: Users can permanently delete todos they no longer need

**Independent Test**: Sign in → Create todo → Delete → Confirmation dialog → Confirm → Todo removed from list and database

**Depends On**: US2 (need existing todos to delete)

### Backend - Delete Endpoint

- [ ] T064 [US5] Implement DELETE /api/todos/{id} in `backend/app/routers/todos.py` (get todo with user_id filter, delete from database, return 204 - FR-023)
- [ ] T065 [US5] Add ownership check to DELETE endpoint in `backend/app/routers/todos.py` (return 403 if todo.user_id != authenticated_user_id - acceptance scenario 4)

### Frontend - Delete UI

- [ ] T066 [US5] Add delete button to TodoItem component in `frontend/components/TodoItem.tsx` ("Delete" icon/button - acceptance scenario 1)
- [ ] T067 [US5] Implement confirmation dialog in TodoItem component `frontend/components/TodoItem.tsx` (show modal "Are you sure you want to delete this todo?" with Confirm/Cancel - acceptance scenario 1)
- [ ] T068 [US5] Implement delete functionality in TodoItem component `frontend/components/TodoItem.tsx` (call DELETE /api/todos/{id} on confirm, remove from UI immediately - acceptance scenario 2)
- [ ] T069 [US5] Implement cancel functionality in confirmation dialog `frontend/components/TodoItem.tsx` (close dialog without deleting todo - acceptance scenario 3)

**US5 Completion Check**: ✅ User can delete todo → confirmation shown → confirmed deletion removes todo → cancel preserves todo

---

## Phase 8: User Story 6 - User Logout (Priority: P6)

**Story Goal**: Users can securely sign out and clear their JWT token

**Independent Test**: Sign in → Navigate to dashboard → Click logout → Token cleared → Redirected to signin → Cannot access dashboard

**Depends On**: US1 (need authentication to logout)

### Frontend - Logout Functionality

- [ ] T070 [US6] Implement logout function in `frontend/lib/auth.ts` (clear JWT token from Better Auth storage, call Better Auth signOut)
- [ ] T071 [US6] Add logout button to Navbar component in `frontend/components/Navbar.tsx` (call logout function, redirect to /auth/signin - acceptance scenario 1)
- [ ] T072 [US6] Enhance protected route check in dashboard layout `frontend/app/dashboard/layout.tsx` (verify JWT token on mount, redirect to signin if missing - acceptance scenario 2)
- [ ] T073 [US6] Handle browser back navigation in dashboard layout `frontend/app/dashboard/layout.tsx` (prevent accessing dashboard after logout - acceptance scenario 3)

**US6 Completion Check**: ✅ User can logout → token cleared → redirected to signin → cannot access protected routes

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Final touches and error handling

### Error Handling & Edge Cases

- [ ] T074 [P] Implement 401 error handling in `frontend/lib/api.ts` (intercept 401 responses, clear token, redirect to signin - edge case: expired token)
- [ ] T075 [P] Add validation error display to all forms in frontend (show 422 errors from backend with field-specific messages - edge case: invalid input)
- [ ] T076 [P] Implement loading states in dashboard page `frontend/app/dashboard/page.tsx` (show spinner while fetching todos)
- [ ] T077 [P] Implement error states in dashboard page `frontend/app/dashboard/page.tsx` (show user-friendly error message for 500 errors - edge case: database failure)

### Documentation

- [ ] T078 [P] Create backend README in `backend/README.md` (setup instructions, running server, migrations, testing)
- [ ] T079 [P] Create frontend README in `frontend/README.md` (setup instructions, running dev server, environment variables)
- [ ] T080 Update root README in project root `README.md` (project overview, link to quickstart.md, architecture diagram)

---

## Dependencies & Execution Strategy

### User Story Dependency Graph

```
US1 (Auth) ← Foundation for all other stories
   ↓
US2 (Create/View Todos) ← Minimum viable product (MVP)
   ↓
US3 (Toggle Status) ← Can be developed in parallel with US4, US5
   ↓
US4 (Edit Todos) ← Can be developed in parallel with US3, US5
   ↓
US5 (Delete Todos) ← Can be developed in parallel with US3, US4
   ↓
US6 (Logout) ← Independent of todo features
```

### Parallel Execution Opportunities

**Within Phase 2 (Foundational)**:
- Tasks T013-T015 (Models) can run in parallel
- Tasks T016-T018 (Auth utilities) can run in parallel after T013-T015
- Tasks T022-T023 (Frontend setup) can run in parallel with backend tasks

**Within User Stories**:
- **US1**: T026-T028 (Schemas) in parallel, T034 (Auth config) parallel with T030-T033 (Backend endpoints)
- **US2**: T039-T041 (Schemas) in parallel, T047-T050 (Components) in parallel after T046
- **US3**: T054-T056 (Frontend) can start after T052 (Backend)
- **US4**: T060-T063 (Frontend) can start after T057-T059 (Backend)
- **US5**: T066-T069 (Frontend) can start after T064-T065 (Backend)
- **US6**: T070-T073 all sequential (small, quick tasks)

**Between User Stories** (after US2 complete):
- US3, US4, US5 can be developed in parallel by different developers
- US6 can be developed in parallel with US3-US5

### MVP Scope (Recommended)

**Minimum Viable Product = US1 + US2**
- US1: Authentication (signup, signin, JWT)
- US2: Create and view todos

**Why**: This delivers core value (authenticated users can manage a todo list) and can be released independently. US3-US6 are enhancements that can be added incrementally.

### Incremental Delivery Strategy

1. **Sprint 1 (MVP)**: Phase 1-2 (Setup, Foundational) + Phase 3 (US1) + Phase 4 (US2)
   - Delivers: Working authentication + basic todo management
   - Independent test passes: Users can signup, signin, and create/view todos

2. **Sprint 2 (Enhancements)**: Phase 5 (US3) + Phase 6 (US4) + Phase 7 (US5)
   - Delivers: Status tracking + editing + deletion
   - Each story independently testable

3. **Sprint 3 (Polish)**: Phase 8 (US6) + Phase 9 (Polish)
   - Delivers: Secure logout + error handling + documentation
   - Production-ready application

---

## Implementation Strategy

### Agent Assignment

Based on Claude Code agent delegation from CLAUDE.md:

- **Database Agent** (`neon-db-optimizer`): T009-T012, T020-T021 (database setup, migrations, connection pooling)
- **Auth Agent** (`auth-security-handler`): T016-T018, T026-T033, T034, T070 (JWT, password hashing, auth endpoints, Better Auth config)
- **Backend Agent** (`fastapi-backend-dev`): T013-T015, T019, T039-T045, T052-T053, T057-T059, T064-T065 (models, endpoints, CRUD operations)
- **Frontend Agent** (`nextjs-ui-generator`): T022-T025, T035-T038, T046-T051, T054-T056, T060-T063, T066-T069, T071-T077 (UI components, pages, forms)

### Task Execution Tips

1. **Follow sequence**: Complete phases in order (Setup → Foundational → User Stories by priority)
2. **Leverage parallelization**: Use [P] markers to identify tasks that can run simultaneously
3. **Test independently**: After each user story phase, verify the independent test criteria passes
4. **Use exact file paths**: All tasks include precise file paths for implementation
5. **Reference specs**: Each task references relevant FRs (functional requirements) from spec.md

---

## Task Summary

**Total Tasks**: 80
- Phase 1 (Setup): 8 tasks
- Phase 2 (Foundational): 17 tasks
- Phase 3 (US1 - Auth): 13 tasks
- Phase 4 (US2 - Create/View): 13 tasks
- Phase 5 (US3 - Status): 5 tasks
- Phase 6 (US4 - Edit): 7 tasks
- Phase 7 (US5 - Delete): 6 tasks
- Phase 8 (US6 - Logout): 4 tasks
- Phase 9 (Polish): 7 tasks

**Parallel Opportunities**: 24 tasks marked with [P]

**Critical Path**: T001-T021 (Setup + Foundational) → T026-T038 (US1) → T039-T051 (US2) → 19 tasks total for MVP

**Estimated Completion**:
- MVP (US1+US2): ~38 tasks (Phases 1-4)
- Full Feature (US1-US6): ~73 tasks (Phases 1-8)
- Production Ready: 80 tasks (all phases)

---

**Ready for implementation**: Run `/sp.implement` to begin executing tasks via specialized agents.

**Constitution Compliance**: ✅ All tasks derived from spec.md requirements, organized by user story for independent testing, precise file paths included, agent assignments aligned with CLAUDE.md delegation model.
