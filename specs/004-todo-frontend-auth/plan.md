# Implementation Plan: Todo Frontend with Better Auth

**Branch**: `004-todo-frontend-auth` | **Date**: 2026-02-09 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/004-todo-frontend-auth/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a Next.js 16+ frontend application with Better Auth integration for user authentication and task management. The frontend consumes an existing FastAPI backend (specs/003-task-api-jwt) via JWT-authenticated REST API calls. Users can signup, signin, logout, and manage their personal todo tasks through a secure, responsive web interface.

**Key Technical Approach**:
- Next.js App Router for file-based routing and server components
- Better Auth for JWT-based authentication state management
- Centralized API client with automatic JWT token attachment
- Protected route middleware for authentication enforcement
- Environment-based configuration for API URL and auth secrets

## Technical Context

**Language/Version**: TypeScript 5.x with Next.js 16+
**Primary Dependencies**: Next.js 16+, Better Auth (latest), React 19+, TypeScript 5.x
**Storage**: Browser sessionStorage for JWT tokens (development); httpOnly cookies preferred for production
**Testing**: Jest with React Testing Library for component tests; Playwright for E2E tests
**Target Platform**: Modern web browsers (Chrome, Firefox, Safari, Edge) - desktop and mobile
**Project Type**: Web application (frontend only, consumes existing backend API)
**Performance Goals**: Page load under 2 seconds, API response handling under 500ms, 60fps UI interactions
**Constraints**: Must not expose JWT secrets to browser, all API calls require authentication, session persistence across refreshes
**Scale/Scope**: 4 main pages (/login, /signup, /dashboard, /dashboard/tasks), ~10-15 React components, supports 10k+ concurrent users (backend-dependent)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Spec-Driven Development
- ✅ **PASS**: Feature has complete spec.md with user stories, requirements, and success criteria
- ✅ **PASS**: All implementation derived from specification
- ✅ **PASS**: No exploratory coding - clear requirements for all features

### Principle II: Security-First Architecture
- ✅ **PASS**: JWT authentication enforced on all protected routes
- ✅ **PASS**: No JWT signing secrets exposed to frontend (BETTER_AUTH_SECRET for session management only)
- ✅ **PASS**: All API calls include Authorization Bearer token
- ✅ **PASS**: User data isolation enforced by backend (frontend respects user_id from token)
- ✅ **PASS**: Frontend handles 401/403 responses gracefully with redirects

### Principle III: Deterministic Behavior
- ✅ **PASS**: All configuration via environment variables (NEXT_PUBLIC_API_URL, BETTER_AUTH_SECRET)
- ✅ **PASS**: No hardcoded API URLs or environment-specific behavior
- ✅ **PASS**: Consistent authentication state across page refreshes

### Principle IV: No Manual Coding
- ✅ **PASS**: Implementation via Claude Code agents (Frontend Agent, Auth Agent)
- ✅ **PASS**: PHRs will be created for all development sessions
- ✅ **PASS**: Plan derived from specification, tasks will derive from plan

### Principle V: Clear Separation of Concerns
- ✅ **PASS**: Frontend communicates with backend only via REST API
- ✅ **PASS**: No direct database access from frontend
- ✅ **PASS**: Authentication handled by Better Auth library
- ✅ **PASS**: API client centralized and abstracted
- ✅ **PASS**: Environment-based API URL configuration

### Principle VI: RESTful API Conventions
- ✅ **PASS**: Frontend consumes existing RESTful backend API (specs/003-task-api-jwt)
- ✅ **PASS**: Uses standard HTTP methods (GET, POST, PUT, PATCH, DELETE)
- ✅ **PASS**: Handles standard status codes (200, 201, 400, 401, 403, 404, 500)

### Principle VII: Task Ownership Enforcement
- ✅ **PASS**: Frontend displays only authenticated user's tasks
- ✅ **PASS**: User ID extracted from JWT token, included in API requests
- ✅ **PASS**: Backend enforces ownership (frontend respects backend authorization)

### Principle VIII: Production-Like Patterns
- ✅ **PASS**: Environment-based configuration from day one (.env.local)
- ✅ **PASS**: Real JWT authentication (no mock/hardcoded tokens)
- ✅ **PASS**: Proper error handling with user-friendly messages
- ✅ **PASS**: Production-ready patterns (API client abstraction, token management)

**Gate Status**: ✅ **ALL GATES PASSED** - Proceed to Phase 0 research

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
frontend/                         # NEW - Next.js 16+ frontend application
├── app/                         # Next.js App Router directory
│   ├── layout.tsx              # Root layout with Better Auth provider
│   ├── page.tsx                # Landing/home page (redirects based on auth)
│   ├── login/
│   │   └── page.tsx            # Login page
│   ├── signup/
│   │   └── page.tsx            # Signup page
│   └── dashboard/              # Protected routes
│       ├── layout.tsx          # Dashboard layout with auth guard
│       ├── page.tsx            # Dashboard home
│       └── tasks/
│           └── page.tsx        # Task management page
│
├── components/                  # Reusable React components
│   ├── auth/
│   │   ├── LoginForm.tsx       # Login form component
│   │   ├── SignupForm.tsx      # Signup form component
│   │   └── AuthGuard.tsx       # Route protection wrapper
│   ├── tasks/
│   │   ├── TaskList.tsx        # Task list display
│   │   ├── TaskItem.tsx        # Individual task component
│   │   ├── TaskForm.tsx        # Create/edit task form
│   │   └── TaskActions.tsx     # Task action buttons
│   ├── ui/
│   │   ├── Button.tsx          # Reusable button
│   │   ├── Input.tsx           # Reusable input field
│   │   ├── LoadingSpinner.tsx  # Loading indicator
│   │   └── ErrorMessage.tsx    # Error display component
│   └── layout/
│       ├── Header.tsx          # App header with navigation
│       └── Footer.tsx          # App footer
│
├── lib/                        # Utility libraries and configurations
│   ├── api/
│   │   ├── client.ts           # Centralized API client with JWT handling
│   │   ├── tasks.ts            # Task API endpoints
│   │   └── auth.ts             # Auth API endpoints (if needed beyond Better Auth)
│   ├── auth/
│   │   ├── better-auth.ts      # Better Auth configuration
│   │   └── hooks.ts            # Custom auth hooks (useUser, useAuth)
│   └── utils/
│       ├── validation.ts       # Form validation helpers
│       └── errors.ts           # Error handling utilities
│
├── types/                      # TypeScript type definitions
│   ├── task.ts                 # Task entity types
│   ├── user.ts                 # User entity types
│   └── api.ts                  # API request/response types
│
├── .env.local                  # Environment variables (git-ignored)
├── .env.example                # Environment variable template
├── next.config.js              # Next.js configuration
├── tsconfig.json               # TypeScript configuration
├── package.json                # Dependencies and scripts
└── README.md                   # Frontend-specific documentation

backend/                         # EXISTING - FastAPI backend (no changes)
├── app/
│   ├── main.py
│   ├── routers/
│   │   └── tasks.py            # Task CRUD endpoints (already implemented)
│   ├── auth/
│   │   └── dependencies.py     # JWT validation (already implemented)
│   └── models/
│       └── task.py             # Task ORM model (already implemented)
└── tests/

specs/                          # Documentation (this feature)
└── 004-todo-frontend-auth/
    ├── spec.md
    ├── plan.md                 # This file
    ├── research.md             # Phase 0 output
    ├── data-model.md           # Phase 1 output
    ├── quickstart.md           # Phase 1 output
    └── contracts/              # Phase 1 output
```

**Structure Decision**: Web application structure (Option 2) with separate `frontend/` and `backend/` directories. Backend already exists from specs/003-task-api-jwt. This feature creates the new `frontend/` directory using Next.js 16+ App Router patterns with file-based routing.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |

**No Violations**: All constitution principles are followed. No complexity justification required.

---

## Phase 0: Research (COMPLETED)

All technical unknowns have been resolved. See [research.md](research.md) for detailed research findings.

**Key Decisions**:
1. ✅ Better Auth with JWT for authentication state management
2. ✅ Centralized API client using native `fetch` with interceptors
3. ✅ Next.js middleware + layout guards for protected routes
4. ✅ React Hook Form + Zod for form validation
5. ✅ React hooks + Context API for auth state, direct API calls for tasks
6. ✅ Toast notifications for actions, inline errors for forms
7. ✅ Tailwind CSS for utility-first styling
8. ✅ Jest + RTL for components, Playwright for E2E tests

---

## Phase 1: Design & Contracts (COMPLETED)

### Generated Artifacts

1. **data-model.md** ✅
   - TypeScript types for User, Task, API responses
   - Form input types with validation rules
   - Type guards and utilities
   - Data flow diagram

2. **contracts/api-endpoints.md** ✅
   - Complete API endpoint specifications
   - Request/response examples for all operations
   - Error response formats
   - Frontend API client implementation patterns

3. **quickstart.md** ✅
   - Setup instructions (Node.js, dependencies, environment variables)
   - Development workflow
   - Testing procedures
   - Common issues and troubleshooting

4. **Agent Context Updated** ✅
   - CLAUDE.md updated with frontend technologies
   - Added: TypeScript 5.x, Next.js 16+, Better Auth, React 19+
   - Active Technologies section reflects current stack

---

## Phase 2: Implementation Tasks

**Status**: Ready for `/sp.tasks` command

The planning phase is complete. All design artifacts have been generated:
- ✅ Technical context defined
- ✅ Constitution check passed (all gates green)
- ✅ Project structure documented
- ✅ Research completed (all unknowns resolved)
- ✅ Data model defined (TypeScript types)
- ✅ API contracts specified (endpoint documentation)
- ✅ Quickstart guide created (setup instructions)
- ✅ Agent context updated (CLAUDE.md)

**Next Command**: `/sp.tasks`

This will generate:
- Dependency-ordered task breakdown
- Tasks grouped by user story (P1, P2, P3)
- Clear acceptance criteria for each task
- Agent assignments (Frontend Agent, Auth Agent)

---

## Dependencies and Constraints

### External Dependencies
- **Backend API**: FastAPI backend from specs/003-task-api-jwt must be running at NEXT_PUBLIC_API_URL
- **Node.js**: Version 18+ required for Next.js 16+
- **Better Auth**: NPM package for authentication state management
- **Neon PostgreSQL**: Backend database (no frontend database needed)

### Technical Constraints
- **No Backend Changes**: Frontend must consume existing backend API without modifications
- **JWT Token Format**: Must match backend token format (user_id in "sub" claim)
- **CORS Configuration**: Backend must allow requests from http://localhost:3000
- **Environment Variables**: Secrets must be externalized via .env.local
- **Browser Support**: Modern browsers only (Chrome, Firefox, Safari, Edge latest 2 versions)

### Development Constraints
- **No Manual Coding**: Implementation via Claude Code agents only
- **Spec-Driven**: All work must derive from specifications
- **Production Patterns**: No development-only shortcuts (proper error handling, env config from start)
- **Security-First**: JWT tokens required on all protected routes, no secrets in browser

---

## Implementation Strategy

### Agent Delegation

1. **Frontend Agent** (`nextjs-ui-generator`)
   - Create Next.js pages and layouts
   - Build React components (forms, task list, UI elements)
   - Implement responsive design with Tailwind CSS
   - Handle routing and navigation

2. **Auth Agent** (`auth-security-handler`)
   - Configure Better Auth integration
   - Implement JWT token management
   - Create authentication middleware
   - Build login/signup flows

### Implementation Order (by Priority)

**P1 - Authentication Foundation** (User Stories 1 & 3):
1. Setup Next.js project and dependencies
2. Configure Better Auth with JWT
3. Create API client with JWT interceptors
4. Build login and signup pages
5. Implement protected route middleware
6. Test end-to-end auth flow

**P2 - Task Management** (User Story 2):
7. Create dashboard layout with navigation
8. Build task list component
9. Implement task creation form
10. Add task edit functionality
11. Add task delete with confirmation
12. Implement task completion toggle

**P3 - User Experience** (User Story 4):
13. Add error handling and toast notifications
14. Implement loading states
15. Add form validation feedback
16. Polish responsive design
17. Test edge cases and error scenarios

---

## Success Criteria Validation

From spec.md, the implementation will be considered successful when:

- ✅ SC-001: Users complete signup in under 1 minute
- ✅ SC-002: Login and dashboard access in under 5 seconds
- ✅ SC-003: 100% of API requests include JWT tokens (enforced by API client)
- ✅ SC-004: Task operations provide feedback in under 2 seconds
- ✅ SC-005: Authentication state persists across page refreshes (Better Auth)
- ✅ SC-006: Zero unhandled errors (error boundaries + try/catch)
- ✅ SC-007: Unauthenticated users redirected to login (middleware)
- ✅ SC-008: User-friendly error messages (toast notifications)
- ✅ SC-009: Sessions active for 1 hour (JWT expiration)
- ✅ SC-010: 95% first-time task creation success (validated forms)

---

## Risk Assessment

### Low Risk
- ✅ **Backend API exists**: No backend development needed
- ✅ **Well-defined requirements**: Complete spec with acceptance criteria
- ✅ **Proven technologies**: Next.js, Better Auth, Tailwind are battle-tested
- ✅ **Clear architecture**: Constitution provides implementation guidelines

### Medium Risk
- ⚠️ **Better Auth integration**: First time using this library (mitigated by research phase)
- ⚠️ **JWT secret synchronization**: Must match backend secret exactly (documented in quickstart)

### Mitigation Strategies
- Better Auth integration: Detailed implementation patterns in research.md
- JWT secret mismatch: Clear instructions in quickstart.md, validation in testing
- CORS issues: Documented in troubleshooting section

---

## Post-Implementation

After `/sp.implement` completes:

1. **Testing**
   - Run E2E tests with Playwright
   - Verify all success criteria met
   - Test error scenarios

2. **Documentation**
   - Create PHR for implementation session
   - Document any ADRs for significant decisions
   - Update README with deployment instructions

3. **Review**
   - Verify constitution compliance
   - Check code quality (linting, type checking)
   - Validate security (no secrets exposed, JWT required)

4. **Deployment Prep**
   - Build production bundle: `npm run build`
   - Test production build: `npm start`
   - Prepare environment variables for production
   - Configure httpOnly cookies for token storage

---

## Summary

Planning phase complete. All prerequisites met for implementation:

- ✅ **Specification**: Complete feature spec with 4 user stories, 17 requirements, 10 success criteria
- ✅ **Constitution Check**: All 8 principles pass
- ✅ **Research**: All technical unknowns resolved, implementation patterns defined
- ✅ **Data Model**: TypeScript types defined for all entities
- ✅ **API Contracts**: Complete endpoint documentation with examples
- ✅ **Quickstart**: Setup and troubleshooting guide created
- ✅ **Agent Context**: CLAUDE.md updated with frontend stack

**Ready for Implementation**: Run `/sp.tasks` to generate task breakdown.

**Estimated Scope**:
- ~15-20 implementation tasks
- ~10-15 React components
- ~4 main pages with App Router
- ~5 TypeScript type files
- ~2-3 utility modules (API client, validation, auth)
