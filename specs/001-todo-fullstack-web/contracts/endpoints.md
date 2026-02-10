# API Endpoints Summary

**Feature**: 001-todo-fullstack-web
**Base URL**: `http://localhost:8000` (development), `https://api.production.com` (production)
**Authentication**: JWT Bearer tokens (except auth endpoints)

## Endpoint Overview

| Endpoint | Method | Auth Required | Description | Spec Reference |
|----------|--------|---------------|-------------|----------------|
| `/api/auth/signup` | POST | No | Create user account | FR-001, FR-002, FR-003 |
| `/api/auth/signin` | POST | No | Sign in and get JWT token | FR-006, FR-007, FR-008 |
| `/api/todos` | GET | Yes | List user's todos | FR-018, FR-019, FR-020 |
| `/api/todos` | POST | Yes | Create new todo | FR-014, FR-015, FR-016, FR-017 |
| `/api/todos/{id}` | GET | Yes | Get single todo | FR-024, FR-025 |
| `/api/todos/{id}` | PATCH | Yes | Update todo | FR-021, FR-022, FR-024, FR-025 |
| `/api/todos/{id}` | DELETE | Yes | Delete todo | FR-023, FR-024, FR-025 |
| `/api/todos/{id}/toggle` | POST | Yes | Toggle completion status | FR-021 |

---

## Authentication Endpoints

### POST /api/auth/signup

**Purpose**: Register a new user account

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Success Response (201)**:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user_id": 1,
  "email": "user@example.com",
  "expires_in": 3600
}
```

**Error Responses**:
- `400 Bad Request`: Invalid email format or password doesn't meet requirements
- `422 Unprocessable Entity`: Email already registered

**Validation Rules**:
- Email: Valid format, max 255 characters, unique
- Password: Min 8 chars, at least 1 uppercase, 1 lowercase, 1 number

---

### POST /api/auth/signin

**Purpose**: Authenticate user and receive JWT token

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Success Response (200)**:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user_id": 1,
  "email": "user@example.com",
  "expires_in": 3600
}
```

**Error Responses**:
- `401 Unauthorized`: Invalid email or password

**Token Details**:
- Algorithm: HS256
- Expiration: 1 hour (3600 seconds)
- Payload: `{user_id, email, exp}`
- Secret: Shared between Better Auth (frontend) and FastAPI (backend) via `JWT_SECRET` env var

---

## Todo CRUD Endpoints

### GET /api/todos

**Purpose**: List all todos for authenticated user

**Headers**:
```
Authorization: Bearer <jwt_token>
```

**Query Parameters**: None (automatically filtered by user_id from JWT)

**Success Response (200)**:
```json
[
  {
    "id": 42,
    "title": "Buy groceries",
    "description": "Milk, eggs, bread, and coffee",
    "status": "pending",
    "user_id": 1,
    "created_at": "2026-02-07T10:35:00Z",
    "updated_at": "2026-02-07T10:35:00Z"
  },
  {
    "id": 41,
    "title": "Finish project",
    "description": null,
    "status": "complete",
    "user_id": 1,
    "created_at": "2026-02-06T15:20:00Z",
    "updated_at": "2026-02-07T09:15:00Z"
  }
]
```

**Ordering**: Newest first (reverse chronological by `created_at`)

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token

**Data Isolation**: Only returns todos where `user_id` matches authenticated user's ID from JWT

---

### POST /api/todos

**Purpose**: Create a new todo for authenticated user

**Headers**:
```
Authorization: Bearer <jwt_token>
```

**Request Body**:
```json
{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and coffee"
}
```

**Success Response (201)**:
```json
{
  "id": 42,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and coffee",
  "status": "pending",
  "user_id": 1,
  "created_at": "2026-02-07T10:35:00Z",
  "updated_at": "2026-02-07T10:35:00Z"
}
```

**Error Responses**:
- `400 Bad Request`: Title is empty or exceeds 200 characters
- `401 Unauthorized`: Missing or invalid JWT token
- `422 Unprocessable Entity`: Description exceeds 1000 characters

**Defaults**:
- `status`: "pending"
- `user_id`: Automatically set from JWT token (cannot be overridden)

---

### GET /api/todos/{todo_id}

**Purpose**: Retrieve a single todo by ID

**Headers**:
```
Authorization: Bearer <jwt_token>
```

**Path Parameters**:
- `todo_id` (integer): Todo identifier

**Success Response (200)**:
```json
{
  "id": 42,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and coffee",
  "status": "pending",
  "user_id": 1,
  "created_at": "2026-02-07T10:35:00Z",
  "updated_at": "2026-02-07T10:35:00Z"
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Todo belongs to another user
- `404 Not Found`: Todo ID doesn't exist

**Ownership Check**: Verifies `todo.user_id == authenticated_user_id` from JWT

---

### PATCH /api/todos/{todo_id}

**Purpose**: Update one or more fields of a todo

**Headers**:
```
Authorization: Bearer <jwt_token>
```

**Path Parameters**:
- `todo_id` (integer): Todo identifier

**Request Body** (partial update, all fields optional):
```json
{
  "title": "Buy groceries and supplies",
  "description": "Milk, eggs, bread, coffee, and paper towels",
  "status": "complete"
}
```

**Success Response (200)**:
```json
{
  "id": 42,
  "title": "Buy groceries and supplies",
  "description": "Milk, eggs, bread, coffee, and paper towels",
  "status": "complete",
  "user_id": 1,
  "created_at": "2026-02-07T10:35:00Z",
  "updated_at": "2026-02-07T11:45:00Z"
}
```

**Error Responses**:
- `400 Bad Request`: Validation error (e.g., title empty)
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Todo belongs to another user
- `404 Not Found`: Todo ID doesn't exist
- `422 Unprocessable Entity`: Invalid status value (must be "pending" or "complete")

**Updateable Fields**:
- `title`: 1-200 characters
- `description`: 0-1000 characters
- `status`: "pending" or "complete"

**Immutable Fields**:
- `id`: Cannot be changed
- `user_id`: Cannot be changed (ownership is permanent)
- `created_at`: Cannot be changed
- `updated_at`: Automatically updated to current timestamp

---

### DELETE /api/todos/{todo_id}

**Purpose**: Permanently delete a todo

**Headers**:
```
Authorization: Bearer <jwt_token>
```

**Path Parameters**:
- `todo_id` (integer): Todo identifier

**Success Response (204)**:
No content (empty body)

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Todo belongs to another user
- `404 Not Found`: Todo ID doesn't exist

**Irreversible**: Todo is permanently removed from database. No soft delete or recovery mechanism.

---

### POST /api/todos/{todo_id}/toggle

**Purpose**: Toggle todo status between "pending" and "complete"

**Headers**:
```
Authorization: Bearer <jwt_token>
```

**Path Parameters**:
- `todo_id` (integer): Todo identifier

**Request Body**: None (idempotent toggle)

**Success Response (200)**:
```json
{
  "id": 42,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and coffee",
  "status": "complete",
  "user_id": 1,
  "created_at": "2026-02-07T10:35:00Z",
  "updated_at": "2026-02-07T11:50:00Z"
}
```

**Behavior**:
- If current status is "pending", changes to "complete"
- If current status is "complete", changes to "pending"

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Todo belongs to another user
- `404 Not Found`: Todo ID doesn't exist

**Use Case**: Checkbox toggle in UI (single click/tap to mark done/undone)

---

## HTTP Status Codes

| Code | Meaning | When Used |
|------|---------|-----------|
| 200 OK | Success | GET, PATCH, POST (toggle) |
| 201 Created | Resource created | POST (signup, create todo) |
| 204 No Content | Success, no body | DELETE |
| 400 Bad Request | Validation error | Invalid input format |
| 401 Unauthorized | Auth failure | Missing/invalid/expired token |
| 403 Forbidden | Insufficient permissions | Accessing another user's todo |
| 404 Not Found | Resource doesn't exist | Todo ID not found |
| 422 Unprocessable Entity | Semantic validation error | Email already exists, title too long |
| 500 Internal Server Error | Server failure | Unhandled exceptions |

---

## Error Response Format

All error responses follow consistent JSON structure (FR-037):

```json
{
  "detail": "Human-readable error message"
}
```

**Examples**:
- `{"detail": "Authentication required"}`
- `{"detail": "Invalid token"}`
- `{"detail": "Token expired"}`
- `{"detail": "Forbidden: You do not have permission to access this resource"}`
- `{"detail": "Email already registered"}`
- `{"detail": "Invalid email or password"}`
- `{"detail": "Todo not found"}`

---

## CORS Configuration

**Development**:
- Allowed Origins: `http://localhost:3000` (Next.js dev server)
- Allowed Methods: GET, POST, PATCH, DELETE, OPTIONS
- Allowed Headers: Authorization, Content-Type
- Allow Credentials: true (for httpOnly cookies)

**Production**:
- Allowed Origins: `https://your-frontend-domain.com` (from `CORS_ORIGINS` env var)
- Same methods, headers, credentials as development

---

## Rate Limiting (Future)

Not implemented in initial version. Consider adding in future:
- Signup: 5 attempts per hour per IP
- Signin: 10 attempts per hour per IP
- Todo operations: 1000 requests per hour per user

---

## Constitution Compliance

✅ **RESTful API Conventions (Principle VI)**:
- Resources use plural nouns (`/todos`, not `/todo`)
- HTTP methods match intent (GET=read, POST=create, PATCH=update, DELETE=delete)
- Status codes are semantic and consistent
- Response bodies use consistent JSON structure
- Error responses include human-readable messages

✅ **Security-First Architecture (Principle II)**:
- All todo endpoints require JWT authentication
- Token validation enforced at middleware layer
- User ownership verified for every todo operation
- 401 for missing/invalid tokens
- 403 for unauthorized access to other users' data

✅ **Task Ownership Enforcement (Principle VII)**:
- All todo queries filter by `user_id` from JWT token
- Cannot access, modify, or delete another user's todos
- 403 Forbidden returned for ownership violations
- User ID extracted from verified JWT (not request body)

✅ **Clear Separation of Concerns (Principle V)**:
- Frontend communicates only via REST API
- No direct database access from frontend
- Backend remains stateless (no sessions)
- API contracts versioned and documented

This API design implements all 37 functional requirements from the specification while maintaining strict RESTful conventions and security controls.
