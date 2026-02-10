<!--
Sync Impact Report:
Version change: 1.0.0 → 1.1.0
Modified principles:
  - Principle II: Security-First Architecture → expanded with frontend-specific auth requirements
  - Principle V: Clear Separation of Concerns → clarified frontend-backend boundary with JWT
Added sections:
  - Frontend-Specific Security Standards
  - Better Auth Integration Requirements
  - API Client Configuration Standards
Removed sections: N/A
Templates requiring updates:
  ✅ .specify/templates/plan-template.md (Constitution Check section aligned)
  ✅ .specify/templates/spec-template.md (User story format matches spec-driven principle)
  ✅ .specify/templates/tasks-template.md (Task organization reflects separation of concerns)
  ✅ CLAUDE.md (Frontend agent delegation patterns documented)
Follow-up TODOs: None
-->

# Multi-User Todo Full-Stack Web Application Constitution

## Core Principles

### I. Spec-Driven Development (NON-NEGOTIABLE)

All implementation MUST be derived strictly from written specifications. No code may be written without a corresponding specification document defining requirements, acceptance criteria, and expected behavior.

**Rationale**: Ensures traceability, prevents scope creep, enables automated compliance validation, and guarantees that all work maps to documented user needs.

**Enforcement**:
- Every feature MUST have a `spec.md` file before planning begins
- Every task MUST reference its source specification
- Pull requests MUST include links to relevant specs
- No "exploratory coding" or "quick fixes" without specification updates

### II. Security-First Architecture

Security considerations MUST be addressed at every layer: authentication, authorization, data isolation, and transport. All security decisions must be made explicit and documented. This includes both backend API security and frontend authentication state management.

**Rationale**: Multi-user applications require rigorous security controls to prevent unauthorized access and data breaches. Security cannot be retrofitted—it must be designed in from the start. Frontend applications must never expose secrets and must maintain consistent authentication state.

**Enforcement**:
- All API endpoints MUST validate JWT tokens before processing requests
- Frontend MUST include JWT token in `Authorization: Bearer <token>` header for every authenticated API call
- Users MUST only access their own data (enforced at database query level)
- All secrets MUST be stored in environment variables, never in code or client-side storage
- Authentication failures MUST return appropriate HTTP status codes (401, 403)
- Password storage MUST use industry-standard hashing (bcrypt, argon2)
- Frontend MUST handle token expiration gracefully and prompt re-authentication
- No secrets (API keys, JWT secrets) may be exposed to the client/browser
- Authentication state MUST remain consistent across page refreshes and navigation

### III. Deterministic Behavior

The same input MUST produce the same output across all environments (development, staging, production). No environment-specific behavior, hidden state, or non-reproducible results.

**Rationale**: Enables reliable testing, debugging, and deployment. Prevents "works on my machine" problems and ensures predictable production behavior.

**Enforcement**:
- All configuration MUST be externalized via environment variables
- No hardcoded values that differ between environments
- Database operations MUST use transactions for consistency
- API responses MUST be deterministic (no random data without seeded generators)

### IV. No Manual Coding

All code MUST be generated via Claude Code and Spec-Kit Plus following the agentic development workflow. Manual code edits are prohibited except for emergency hotfixes (which must be retro-documented).

**Rationale**: Ensures consistency with specifications, maintains audit trail through PHRs, enables reproducibility, and validates the agentic development methodology.

**Enforcement**:
- All commits MUST include co-authorship: `Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>`
- Prompt History Records (PHRs) MUST be created for every development session
- Code reviews MUST verify that implementation matches specifications
- Manual edits require immediate PHR documentation and spec updates

### V. Clear Separation of Concerns

Frontend, backend, database, and authentication layers MUST remain independent with well-defined interfaces. No layer may directly access implementation details of another layer. The frontend communicates with the backend exclusively through RESTful API calls with JWT authentication.

**Rationale**: Enables parallel development, independent testing, technology substitution, and clear ownership boundaries. Prevents tight coupling that makes changes expensive. Frontend-backend separation ensures security boundaries are maintained.

**Enforcement**:
- Frontend MUST communicate with backend only via REST API with JWT tokens
- Frontend MUST NOT have direct database access
- Backend MUST communicate with database only via SQLModel ORM
- Authentication MUST be handled by Better Auth with JWT tokens
- No shared state between layers (stateless backend required)
- API contracts MUST be documented and versioned
- Frontend MUST use environment variables for API base URL configuration

### VI. RESTful API Conventions

All API endpoints MUST follow RESTful design principles with consistent resource naming, proper HTTP methods, and standard status codes.

**Rationale**: Provides predictable API behavior, enables caching and tooling integration, and follows industry standards for web APIs.

**Enforcement**:
- Resources MUST use plural nouns (e.g., `/api/todos`, not `/api/todo`)
- HTTP methods MUST match intent: GET (read), POST (create), PUT/PATCH (update), DELETE (delete)
- Status codes MUST be semantic:
  - 200 OK (success)
  - 201 Created (resource created)
  - 400 Bad Request (validation error)
  - 401 Unauthorized (missing/invalid token)
  - 403 Forbidden (authenticated but insufficient permissions)
  - 404 Not Found (resource doesn't exist)
  - 422 Unprocessable Entity (semantic validation error)
  - 500 Internal Server Error (unexpected server failure)
- Response bodies MUST use consistent JSON structure
- Error responses MUST include human-readable messages for frontend display

### VII. Task Ownership Enforcement

Every task entity MUST be owned by exactly one user. All operations on tasks (read, update, delete) MUST verify ownership at the API layer before processing.

**Rationale**: Core security requirement for multi-user systems. Prevents unauthorized access to other users' data and enforces data isolation.

**Enforcement**:
- Database schema MUST include `user_id` foreign key on tasks table
- API endpoints MUST extract user ID from verified JWT token
- Database queries MUST filter by `user_id` (e.g., `WHERE user_id = {authenticated_user_id}`)
- Attempting to access another user's tasks MUST return 403 Forbidden
- No "admin" bypass without explicit authorization check
- Frontend MUST only display tasks belonging to the authenticated user

### VIII. Production-Like Patterns

Development practices MUST mirror production requirements from the start. No "shortcuts" that would need to be rewritten for production deployment.

**Rationale**: Ensures smooth production deployment, prevents technical debt accumulation, validates that development environment matches production realities, and avoids expensive rewrites later.

**Enforcement**:
- Environment-based configuration (`.env` files) MUST be used from day one
- Authentication MUST use real JWT tokens (no mock/hardcoded auth in development)
- API client MUST be properly abstracted with base URL configuration
- Error handling MUST be production-ready (user-friendly messages, proper logging)
- No debug-only code paths that differ from production behavior
- Database MUST be persistent (Neon PostgreSQL, not SQLite or in-memory)
- CORS configuration MUST be explicit and environment-specific

## Technology Stack Constraints

The following technology choices are MANDATORY and MUST NOT be substituted:

| Layer | Technology | Version | Rationale |
|-------|-----------|---------|-----------|
| **Frontend** | Next.js (App Router) | 16+ | Modern React framework with server components, file-based routing, and built-in optimizations |
| **Backend** | Python FastAPI | Latest stable | High-performance async framework with automatic API documentation and Pydantic validation |
| **ORM** | SQLModel | Latest stable | Type-safe ORM built on SQLAlchemy and Pydantic, integrates with FastAPI |
| **Database** | Neon Serverless PostgreSQL | N/A | Serverless PostgreSQL with automatic scaling, branching, and scale-to-zero for cost efficiency |
| **Authentication** | Better Auth | Latest stable | Modern auth library with JWT support, session management, and multiple provider integration |

**Additional constraints**:
- Database MUST be persistent (not in-memory or file-based)
- Backend MUST remain stateless (no in-memory session storage)
- JWT secrets MUST be shared via environment variables only
- Frontend MUST NOT have direct database access (API-only communication)

## Security Requirements

### Authentication & Authorization

1. **JWT Token Requirement**
   - All API routes MUST require a valid JWT token (except `/auth/signup` and `/auth/signin`)
   - Requests without a token MUST return `401 Unauthorized`
   - Expired tokens MUST return `401 Unauthorized` with message "Token expired"
   - Invalid tokens MUST return `401 Unauthorized` with message "Invalid token"

2. **Token Validation Flow**
   - Frontend makes API call with `Authorization: Bearer <token>` header
   - Backend middleware extracts token and verifies signature using shared JWT secret
   - Backend decodes token to extract user claims (user ID, email, expiration)
   - Backend matches user ID from token against user ID in URL/request parameters
   - Backend proceeds only if validation passes

3. **Token Lifecycle**
   - JWT tokens MUST support expiration (recommended: 1 hour)
   - Refresh tokens SHOULD be implemented for longer sessions
   - Tokens MUST be invalidated on logout (frontend removes token)
   - Tokens SHOULD be stored in httpOnly cookies when possible (localStorage acceptable for development)

### Frontend-Specific Security Standards

1. **No Client-Side Secrets**
   - JWT signing secrets MUST NEVER be exposed to the frontend
   - Backend API keys MUST NEVER be included in frontend code or environment variables
   - Only public configuration (API base URL) may be exposed via `NEXT_PUBLIC_*` variables

2. **Authentication State Management**
   - Auth state (logged in/out, current user) MUST be consistent across page refreshes
   - Protected routes MUST redirect unauthenticated users to login
   - Unauthorized API responses (401) MUST trigger automatic logout and redirect to login
   - Token storage MUST be secure (httpOnly cookies preferred, sessionStorage acceptable)

3. **User-Friendly Error Handling**
   - Network errors MUST display helpful messages (not raw error objects)
   - Authentication errors MUST explain what went wrong ("Invalid credentials", "Session expired")
   - Validation errors MUST highlight specific fields with problems
   - API errors MUST be caught and handled gracefully (no unhandled promise rejections)

### Data Isolation

1. **User-Specific Filtering**
   - Database queries MUST filter by authenticated user's ID
   - Example: `SELECT * FROM todos WHERE user_id = {jwt_user_id}`
   - Cross-user data access MUST return `403 Forbidden`
   - Frontend MUST only request and display the current user's data

2. **Input Validation**
   - All API inputs MUST be validated using Pydantic schemas
   - SQL injection MUST be prevented via ORM parameter binding
   - XSS prevention MUST be handled by framework defaults (React escaping)
   - Frontend forms MUST validate input before submission (client-side validation for UX, server-side for security)

### Secret Management

1. **No Hardcoded Secrets**
   - JWT secrets, database URLs, API keys MUST be in `.env` files
   - `.env` files MUST be in `.gitignore`
   - Production secrets MUST use secure secret management (not committed `.env` files)

2. **Environment Variable Structure**
   - Frontend: `NEXT_PUBLIC_API_URL`, `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`
   - Backend: `DATABASE_URL`, `JWT_SECRET`, `CORS_ORIGINS`
   - Frontend MUST NOT have access to `JWT_SECRET` (backend-only)

## Development Standards

### Workflow (Agentic Dev Stack)

All features MUST follow this workflow:

1. **Specification** (`/sp.specify`)
   - Write feature requirements in `specs/<feature>/spec.md`
   - Define user stories with acceptance criteria
   - Identify affected components (frontend, backend, database, auth)

2. **Planning** (`/sp.plan`)
   - Design architecture in `specs/<feature>/plan.md`
   - Define API contracts, database schemas, component structure
   - Document architectural decisions

3. **Task Breakdown** (`/sp.tasks`)
   - Generate actionable tasks in `specs/<feature>/tasks.md`
   - Order by dependencies
   - Tag by responsible agent (auth, frontend, backend, database)

4. **Implementation** (`/sp.implement`)
   - Execute tasks via specialized agents
   - Validate acceptance criteria
   - Run tests after each task

5. **Documentation**
   - Create Prompt History Record (PHR) for the session
   - Document Architectural Decision Records (ADRs) for significant choices

### Agent Delegation

Work MUST be delegated to specialized agents based on domain:

| Domain | Agent | Subagent Type |
|--------|-------|---------------|
| Authentication | Auth Agent | `auth-security-handler` |
| Frontend UI | Frontend Agent | `nextjs-ui-generator` |
| Database | Database Agent | `neon-db-optimizer` |
| Backend API | Backend Agent | `fastapi-backend-dev` |

**Frontend Agent Responsibilities**:
- Create Next.js 16+ App Router pages and components
- Implement responsive UI with proper layouts
- Integrate Better Auth for authentication
- Build API client with JWT token management
- Handle authentication state and protected routes
- Implement user-friendly error handling

**Auth Agent Responsibilities**:
- Configure Better Auth with JWT token generation
- Implement signup/signin endpoints
- Create token validation middleware
- Handle session management and refresh tokens

### Code Quality

1. **Testing**
   - All API endpoints MUST have integration tests
   - Authentication flows MUST be tested end-to-end
   - Database operations MUST be tested with real database (not mocks)
   - Frontend components SHOULD have unit tests for complex logic

2. **Error Handling**
   - All errors MUST be caught and return proper HTTP status codes
   - Error messages MUST be user-friendly (no stack traces in production)
   - Backend errors MUST be logged with context
   - Frontend MUST display actionable error messages to users

3. **Documentation**
   - API endpoints MUST be documented (FastAPI auto-docs)
   - Database schemas MUST be documented in `plan.md`
   - Frontend components SHOULD have JSDoc comments for complex logic
   - Environment variable requirements MUST be documented in README

### Better Auth Integration Requirements

1. **Configuration**
   - Better Auth MUST be configured with JWT token generation
   - Token expiration MUST be set (recommended: 1 hour)
   - Refresh token flow SHOULD be implemented for longer sessions

2. **Frontend Integration**
   - Better Auth hooks/utilities MUST be used for authentication state
   - Login/logout actions MUST use Better Auth client
   - Token retrieval MUST use Better Auth session management

3. **Backend Integration**
   - Backend MUST verify JWT tokens signed by Better Auth
   - Shared JWT secret MUST be configured in both frontend and backend `.env`
   - Token validation middleware MUST extract user ID from JWT claims

### API Client Configuration Standards

1. **Base URL Configuration**
   - API base URL MUST be configurable via `NEXT_PUBLIC_API_URL` environment variable
   - No hardcoded API URLs in component code
   - API client MUST be centralized (single source of truth)

2. **Request Interceptors**
   - API client MUST automatically attach JWT token to all authenticated requests
   - API client MUST handle 401 responses by triggering logout
   - API client MUST provide consistent error handling across all requests

3. **Response Handling**
   - Success responses MUST return data in consistent format
   - Error responses MUST be transformed into user-friendly messages
   - Network errors MUST be caught and handled gracefully

## Governance

### Constitution Authority

This constitution supersedes all other project practices, coding standards, and guidelines. In any conflict, constitution principles take precedence.

### Amendment Process

1. **Proposal**: Document proposed changes with rationale and impact analysis
2. **Review**: Present to stakeholders (development team, project owner)
3. **Approval**: Require explicit approval from project owner
4. **Migration**: Update all dependent templates and documentation
5. **Versioning**: Increment constitution version following semantic versioning

### Semantic Versioning

- **MAJOR** (X.0.0): Backward-incompatible governance changes, principle removals, or redefinitions
- **MINOR** (1.X.0): New principles added, sections expanded, or new standards introduced
- **PATCH** (1.0.X): Clarifications, wording improvements, typo fixes, non-semantic refinements

### Compliance Review

1. **Code Reviews**: All pull requests MUST verify compliance with constitution principles
2. **Architecture Reviews**: All significant decisions MUST be documented in ADRs
3. **Audit Trail**: All development work MUST be documented in PHRs
4. **Complexity Justification**: Any deviation from "simplest viable solution" MUST be explicitly justified

### Runtime Development Guidance

Refer to `CLAUDE.md` for Claude Code-specific execution rules, agent delegation patterns, and workflow automation.

**Version**: 1.1.0 | **Ratified**: 2026-02-07 | **Last Amended**: 2026-02-09
