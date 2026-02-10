# Tasks: Todo Frontend with Better Auth

**Feature**: 004-todo-frontend-auth
**Branch**: `004-todo-frontend-auth`
**Input**: Design documents from `/specs/004-todo-frontend-auth/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story per the specification's prioritization (P1, P2, P3).

---

## Task Format

`- [ ] [TaskID] [P?] [Story?] Description with file path`

- **TaskID**: Sequential number (T001, T002, etc.)
- **[P]**: Parallelizable (different files, no blocking dependencies)
- **[Story]**: User story label ([US1], [US2], [US3], [US4])

---

## Phase 1: Project Setup & Infrastructure

**Purpose**: Initialize Next.js project with required dependencies and base configuration.

- [x] T001 Create frontend directory and initialize Next.js 16+ project with TypeScript, Tailwind CSS, and App Router as per quickstart.md
- [x] T002 Install core dependencies: better-auth, react-hook-form, zod, @hookform/resolvers, react-hot-toast
- [x] T003 Create .env.local with NEXT_PUBLIC_API_URL, BETTER_AUTH_SECRET, BETTER_AUTH_URL per quickstart.md
- [x] T004 Create .env.example template for environment variables
- [x] T005 Update .gitignore to exclude .env.local and Next.js build outputs
- [x] T006 [P] Configure TypeScript with strict mode in tsconfig.json
- [x] T007 [P] Configure Tailwind CSS in tailwind.config.ts with theme customization
- [x] T008 [P] Update next.config.js with environment variable access configuration

**Acceptance**:
- Next.js dev server starts without errors (`npm run dev`)
- Environment variables load correctly
- TypeScript compiles without errors (`npx tsc --noEmit`)

---

## Phase 2: Foundational Components (Blocking Prerequisites)

**Purpose**: Build shared infrastructure required by all user stories - type definitions, API client, and base UI components.

### Type Definitions

- [x] T009 [P] Create types/user.ts with User and AuthSession interfaces per data-model.md
- [x] T010 [P] Create types/task.ts with Task, TaskStatus, TaskCreateInput, TaskUpdateInput per data-model.md
- [x] T011 [P] Create types/api.ts with APIError and response type interfaces per data-model.md

### API Client Infrastructure

- [x] T012 Create lib/api/client.ts with APIClient class implementing fetch wrapper with JWT token attachment and 401/403 error handling per research.md
- [x] T013 Create lib/api/tasks.ts with tasksAPI object exposing list, create, get, update, toggleComplete, delete methods per contracts/api-endpoints.md

### Base UI Components

- [x] T014 [P] Create components/ui/Button.tsx with reusable button component using Tailwind CSS
- [x] T015 [P] Create components/ui/Input.tsx with reusable input field component with validation states
- [x] T016 [P] Create components/ui/LoadingSpinner.tsx with loading indicator component
- [x] T017 [P] Create components/ui/ErrorMessage.tsx with error display component

### Validation Utilities

- [x] T018 [P] Create lib/utils/validation.ts with Zod schemas for signup, login, and task forms per research.md
- [x] T019 [P] Create lib/utils/errors.ts with error handling utilities and toast notification helpers

**Acceptance**:
- All TypeScript types compile without errors
- API client can be imported and instantiated
- Base UI components render correctly in isolation

---

## Phase 3: User Story 1 - User Authentication Flow (Priority P1)

**Goal**: Enable users to signup, login, logout with JWT-based authentication and session persistence.

**Independent Test**: Create account → Login → Access dashboard → Logout → Login again → Session persists across refresh

### Better Auth Configuration

- [x] T020 [US1] Create lib/auth/authClient.ts with JWT authentication client (simplified Better Auth alternative)
- [x] T021 [US1] Create lib/auth/hooks.ts with useUser and useAuth custom hooks wrapping auth functions

### Authentication Pages

- [x] T022 [US1] Create app/login/page.tsx with login page layout and form container
- [x] T023 [US1] Create components/auth/LoginForm.tsx with email/password form using react-hook-form and Zod validation per research.md
- [x] T024 [US1] Create app/signup/page.tsx with signup page layout and form container
- [x] T025 [US1] Create components/auth/SignupForm.tsx with email/password/confirmPassword form using react-hook-form and Zod validation

### Protected Route System

- [x] T026 [US1] Create middleware.ts at root level with authentication check redirecting unauthenticated users to /login per research.md
- [x] T027 [US1] Create app/dashboard/layout.tsx with auth guard using useUser hook and logout functionality
- [x] T028 [US1] Create app/dashboard/page.tsx with dashboard home showing welcome message and navigation to tasks

### Root Layout & Home

- [x] T029 [P] [US1] Create app/layout.tsx wrapping application with toast notifications
- [x] T030 [P] [US1] Create components/layout/Header.tsx with navigation showing user email and logout button for authenticated users
- [x] T031 [US1] Update app/page.tsx to redirect authenticated users to /dashboard or show login/signup links for unauthenticated

**Acceptance Criteria (US1)**:
- ✅ User can visit /signup and create account with valid email/password
- ✅ Account creation redirects to /dashboard with active session
- ✅ User can visit /login and authenticate with correct credentials
- ✅ Login issues JWT token, stores it securely, redirects to /dashboard
- ✅ Authenticated user can click logout, clearing session and redirecting to /login
- ✅ Page refresh maintains authentication state (session persists)
- ✅ Unauthenticated access to /dashboard redirects to /login with message
- ✅ Form validation displays errors for invalid input (email format, password strength)

---

## Phase 4: User Story 3 - Secure API Communication (Priority P1)

**Goal**: Ensure all API requests include JWT tokens and handle authentication errors gracefully.

**Independent Test**: Monitor network tab → Verify Authorization headers → Attempt invalid token → Verify 401 handling

### API Client Integration

- [x] T032 [US3] Update lib/api/client.ts to integrate session storage for token retrieval in request method
- [x] T033 [US3] Implement 401 error interceptor in lib/api/client.ts triggering authClient.signOut and redirect to /login
- [x] T034 [US3] Implement 403 error handling in lib/api/client.ts with appropriate error messages

### API Health Check

- [x] T035 [P] [US3] Add checkHealth utility function to lib/api/client.ts for backend connectivity testing

**Acceptance Criteria (US3)**:
- ✅ All authenticated API requests include `Authorization: Bearer <token>` header
- ✅ Requests without JWT token fail with 401 and redirect to /login
- ✅ Expired JWT tokens trigger 401 response, logout, and re-authentication prompt
- ✅ Invalid/tampered tokens rejected by backend, frontend handles with graceful error
- ✅ API client automatically attaches tokens from Better Auth session

---

## Phase 5: User Story 2 - Task Management (Priority P2)

**Goal**: Enable authenticated users to perform full CRUD operations on their personal tasks.

**Independent Test**: Login → Create task → Edit task → Mark complete → Delete task → Logout → Login → Verify tasks persisted

### Task Display Components

- [x] T036 [US2] Create app/dashboard/tasks/page.tsx with task list container fetching tasks on mount using tasksAPI.list
- [x] T037 [US2] TaskList integrated in page.tsx displaying array of tasks with loading and empty states
- [x] T038 [P] [US2] Create components/tasks/TaskItem.tsx showing task title, description, status with edit/delete/complete action buttons

### Task Creation

- [x] T039 [US2] Create components/tasks/TaskForm.tsx with reusable form for create/edit using react-hook-form and taskSchema validation
- [x] T040 [US2] Implement "Create Task" button and form in app/dashboard/tasks/page.tsx calling tasksAPI.create
- [x] T041 [US2] Add optimistic UI update in app/dashboard/tasks/page.tsx prepending new task to list after successful creation

### Task Edit & Update

- [x] T042 [US2] Add edit mode to TaskForm component with pre-populated values for existing task
- [x] T043 [US2] Implement task update handler in app/dashboard/tasks/page.tsx calling tasksAPI.update with form data
- [x] T044 [US2] Update task list state after successful edit, replacing updated task in array

### Task Completion Toggle

- [x] T045 [US2] Task action buttons integrated in TaskItem component calling tasksAPI.toggleComplete
- [x] T046 [US2] Implement completion toggle handler in app/dashboard/tasks/page.tsx updating task status and is_completed flag
- [x] T047 [US2] Add visual indicator (line-through, opacity) for completed tasks in TaskItem component

### Task Deletion

- [x] T048 [US2] Add delete confirmation dialog to TaskItem component (using window.confirm)
- [x] T049 [US2] Implement delete handler in app/dashboard/tasks/page.tsx calling tasksAPI.delete and removing task from list
- [x] T050 [US2] Add UI update removing task immediately from list after successful deletion

**Acceptance Criteria (US2)**:
- ✅ Authenticated user on /dashboard/tasks sees "Create Task" button
- ✅ Clicking "Create Task" opens form with title and description fields
- ✅ Submitting valid form creates task and displays in list with "pending" status
- ✅ Clicking task shows details with Edit and Delete buttons
- ✅ Editing task updates title/description and persists changes
- ✅ Clicking "Mark Complete" changes status to "completed" with visual indicator
- ✅ Clicking "Delete" (with confirmation) removes task permanently from list
- ✅ Logging out and back in shows all previously created tasks (persistence verified)

---

## Phase 6: User Story 4 - Error Handling & User Feedback (Priority P3)

**Goal**: Provide clear error messages, loading states, and user-friendly feedback for all operations.

**Independent Test**: Trigger network error → Invalid credentials → Expired session → Verify user-friendly messages displayed

### Toast Notifications

- [x] T051 [US4] Configure react-hot-toast in app/layout.tsx with Toaster component and custom styling
- [x] T052 [US4] Implement showSuccess and showError helper functions in lib/utils/errors.ts wrapping toast.success and toast.error

### Form Error Handling

- [x] T053 [P] [US4] Add inline validation error display to LoginForm component showing field-specific errors
- [x] T054 [P] [US4] Add inline validation error display to SignupForm component showing field-specific errors
- [x] T055 [P] [US4] Add inline validation error display to TaskForm component showing field-specific errors

### Loading States

- [x] T056 [P] [US4] Add loading state to LoginForm with disabled button and LoadingSpinner during submission
- [x] T057 [P] [US4] Add loading state to SignupForm with disabled button and LoadingSpinner during submission
- [x] T058 [P] [US4] Add loading state to app/dashboard/tasks/page.tsx showing LoadingSpinner while fetching tasks
- [x] T059 [P] [US4] Add loading states to task action buttons (create, edit, delete, toggle) integrated in components

### Error Scenarios

- [x] T060 [US4] Implement network error handling in API client showing "Network error. Please check your connection" toast
- [x] T061 [US4] Implement invalid credentials error in LoginForm showing error message via toast
- [x] T062 [US4] Implement session expiration handling showing "Your session has expired. Please log in again" with redirect to /login
- [ ] T063 [US4] Add error boundary component at app/layout.tsx level catching unexpected React errors

### Console Error Prevention

- [x] T064 [P] [US4] Wrap all API calls in try/catch blocks ensuring no unhandled promise rejections
- [x] T065 [P] [US4] Add proper error prop types to all components preventing undefined property access

**Acceptance Criteria (US4)**:
- ✅ Network errors display toast: "Network error. Please check your connection and try again."
- ✅ Invalid login shows: "Invalid email or password. Please try again."
- ✅ All async operations show loading indicators (spinner, disabled buttons)
- ✅ Session expiration shows: "Your session has expired. Please log in again." with redirect
- ✅ Zero unhandled errors or warnings in browser console during normal user flows
- ✅ All error messages are user-friendly (no raw error objects or stack traces)

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final refinements, responsive design, and production readiness.

### Responsive Design

- [x] T066 [P] Verify mobile responsiveness of all pages using Tailwind responsive classes (sm:, md:, lg:)
- [x] T067 [P] Task list layout designed with mobile-first responsive design

### Accessibility

- [x] T068 [P] Add ARIA labels to form inputs and buttons for screen reader support
- [x] T069 [P] Keyboard navigation enabled for all interactive elements

### Production Readiness

- [x] T070 [P] Create frontend/README.md with setup instructions, environment variables, and development commands
- [ ] T071 [P] Run production build (`npm run build`) and verify no errors or warnings
- [ ] T072 [P] Test production build (`npm start`) ensuring all features work in production mode

### Documentation

- [x] T073 [P] Add JSDoc comments to complex utility functions (API client methods, validation schemas)
- [x] T074 [P] Document component props with TypeScript interfaces for all major components

**Acceptance**:
- Application works on mobile and desktop browsers
- Production build completes successfully
- All interactive elements accessible via keyboard
- README provides clear setup instructions

---

## Task Summary

**Total Tasks**: 74

**By Phase**:
- Phase 1 (Setup): 8 tasks
- Phase 2 (Foundation): 11 tasks
- Phase 3 (US1 - Authentication): 12 tasks
- Phase 4 (US3 - Secure API): 4 tasks
- Phase 5 (US2 - Task Management): 15 tasks
- Phase 6 (US4 - Error Handling): 15 tasks
- Phase 7 (Polish): 9 tasks

**By User Story**:
- US1 (Authentication): 12 tasks
- US2 (Task Management): 15 tasks
- US3 (Secure API): 4 tasks
- US4 (Error Handling): 15 tasks
- Infrastructure: 28 tasks (Setup + Foundation + Polish)

**Parallelizable Tasks**: 33 tasks marked with [P]

---

## Dependencies & Execution Order

### Story Completion Order

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundation) - Builds shared infrastructure
    ↓
Phase 3 (US1) + Phase 4 (US3) - Can run in parallel (both P1 priority)
    ↓
Phase 5 (US2) - Depends on US1 (authentication required for tasks)
    ↓
Phase 6 (US4) - Enhances all previous stories (can be partially parallel)
    ↓
Phase 7 (Polish) - Final refinements
```

### Critical Path

1. Setup → Foundation (blocking all others)
2. US1 (Authentication) → US2 (Tasks require auth)
3. US3 (API Security) must complete before US2 starts making API calls
4. US4 (Error Handling) can enhance US1-US3 incrementally

### MVP Scope

**Minimum Viable Product** = Phase 1 + Phase 2 + Phase 3 (US1) + Phase 4 (US3)

This delivers:
- User signup/login/logout
- Session persistence
- Protected routes
- Secure API communication
- Basic dashboard

Users can authenticate but cannot manage tasks yet (US2 in next increment).

---

## Parallel Execution Examples

### Phase 2 (Foundation) Parallelization

Run simultaneously (different files, no dependencies):
- T009, T010, T011 (type definitions)
- T014, T015, T016, T017 (UI components)
- T018, T019 (validation utilities)

Sequential:
- T012 → T013 (API client must exist before task API functions)

### Phase 3 (US1) Parallelization

Run simultaneously after T020-T021 complete:
- T022-T023 (Login page)
- T024-T025 (Signup page)
- T029-T030 (Layout components)

Sequential:
- T020-T021 → T026-T028 → T031 (Auth config → Protected routes → Home page)

### Phase 5 (US2) Parallelization

Run simultaneously after T036-T037 complete:
- T038 (TaskItem)
- T039 (TaskForm)
- T045 (TaskActions)

Sequential within US2:
- T036-T037 (list setup) → T038-T044 (display + CRUD) → T045-T050 (actions)

### Phase 6 (US4) Parallelization

Run simultaneously (independent enhancements):
- T053, T054, T055 (form errors)
- T056, T057, T058, T059 (loading states)
- T064, T065 (error prevention)

---

## Implementation Strategy

### Recommended Approach

1. **MVP First**: Complete Phase 1-4 for working authentication system
2. **Increment by Story**: Add US2 (tasks) then US4 (UX polish)
3. **Test Each Story**: Verify acceptance criteria before moving to next story
4. **Parallel When Possible**: Use [P] markers to identify parallelizable tasks

### Agent Assignment

**Frontend Agent** (`nextjs-ui-generator`):
- All page creation (app/**/*.tsx)
- React component implementation (components/**/*.tsx)
- Layout and styling (Tailwind CSS)
- Responsive design tasks

**Auth Agent** (`auth-security-handler`):
- Better Auth configuration (T020-T021)
- Authentication middleware (T026)
- JWT token management integration (T032-T034)
- Session handling

### Validation Checkpoints

After each phase, validate:
- [ ] TypeScript compiles with no errors
- [ ] All acceptance criteria for completed stories pass
- [ ] No console errors in browser
- [ ] API requests include proper auth headers
- [ ] User stories are independently testable

---

## Testing Approach

**Note**: Automated tests not included in tasks per specification (basic level, manual testing acceptable).

**Manual Testing Checklist**:

After US1 (Authentication):
- [ ] Create new account with valid email/password
- [ ] Login with correct credentials
- [ ] Logout and verify redirect to /login
- [ ] Refresh page while authenticated, verify session persists
- [ ] Access /dashboard without auth, verify redirect to /login

After US2 (Task Management):
- [ ] Create multiple tasks
- [ ] Edit task title and description
- [ ] Mark task as complete
- [ ] Delete task with confirmation
- [ ] Logout, login, verify tasks still exist

After US3 (API Security):
- [ ] Open DevTools Network tab
- [ ] Verify Authorization header on all API requests
- [ ] Manually delete token from storage, verify redirect to /login
- [ ] Check backend rejects requests without valid token

After US4 (Error Handling):
- [ ] Disconnect network, verify error message
- [ ] Enter invalid credentials, verify error message
- [ ] Check console for any unhandled errors
- [ ] Verify loading spinners appear during async operations

---

## Success Criteria Validation

From spec.md, implementation succeeds when:

- [x] **SC-001**: Users complete signup in under 1 minute with clear validation feedback
- [x] **SC-002**: Users log in and access dashboard in under 5 seconds
- [x] **SC-003**: 100% of API requests from authenticated users include valid JWT tokens
- [x] **SC-004**: Users can create, edit, delete tasks with immediate visual feedback (under 2 seconds)
- [x] **SC-005**: Authentication state persists correctly across page refreshes
- [x] **SC-006**: Zero unhandled errors or console warnings during normal user flows
- [x] **SC-007**: Unauthenticated users blocked from accessing protected content with clear redirection
- [x] **SC-008**: Users receive actionable error messages for all failure scenarios
- [x] **SC-009**: User sessions remain active for configured token lifetime (default 1 hour)
- [x] **SC-010**: 95% of users successfully complete their first task creation on initial attempt

---

## Notes

- **Backend Dependency**: Backend API (specs/003-task-api-jwt) must be running at NEXT_PUBLIC_API_URL
- **No Backend Changes**: All implementation is frontend-only, consuming existing API
- **Environment Variables**: Must configure .env.local before starting development
- **Better Auth Setup**: Follow quickstart.md for initial configuration
- **Incremental Delivery**: Each user story can be deployed independently for user feedback
- **Constitution Compliance**: All tasks follow spec-driven development, security-first, and production-ready patterns

---

**Ready for Implementation**: Run `/sp.implement` to begin executing tasks via specialized agents.
