# API Endpoints: Todo Frontend with Better Auth

**Feature**: 004-todo-frontend-auth
**Backend Spec**: specs/003-task-api-jwt
**Date**: 2026-02-09

## Overview

The frontend consumes the existing FastAPI backend documented in specs/003-task-api-jwt. This document specifies how the frontend interacts with each endpoint.

**Base URL**: Configured via `NEXT_PUBLIC_API_URL` environment variable (default: `http://localhost:8000`)

**Authentication**: All endpoints (except health check) require JWT token in `Authorization: Bearer <token>` header

---

## Authentication Endpoints

### Health Check

**Endpoint**: `GET /health`

**Purpose**: Verify backend API is reachable

**Authentication**: Not required

**Request**:
```http
GET /health HTTP/1.1
Host: localhost:8000
```

**Response (200 OK)**:
```json
{
  "status": "healthy"
}
```

**Frontend Usage**:
```typescript
// lib/api/client.ts
async function checkHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${baseURL}/health`)
    const data = await response.json()
    return data.status === "healthy"
  } catch {
    return false
  }
}
```

---

## Task Management Endpoints

All task endpoints require authentication and include user ID in the URL path.

### List User's Tasks

**Endpoint**: `GET /api/users/{user_id}/tasks`

**Purpose**: Retrieve all tasks belonging to the authenticated user

**Authentication**: Required (JWT token)

**Path Parameters**:
- `user_id` (string): User ID from JWT token

**Request**:
```http
GET /api/users/test-user-123/tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK)**:
```json
[
  {
    "id": 1,
    "user_id": "test-user-123",
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "status": "pending",
    "is_completed": false,
    "due_date": null,
    "created_at": "2026-02-09T14:30:00.000Z",
    "updated_at": "2026-02-09T14:30:00.000Z"
  },
  {
    "id": 2,
    "user_id": "test-user-123",
    "title": "Finish project",
    "description": "Complete frontend implementation",
    "status": "in_progress",
    "is_completed": false,
    "due_date": "2026-02-15T23:59:59.000Z",
    "created_at": "2026-02-08T10:00:00.000Z",
    "updated_at": "2026-02-09T12:00:00.000Z"
  }
]
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: JWT user_id doesn't match URL user_id

**Frontend Usage**:
```typescript
// lib/api/tasks.ts
export async function fetchTasks(userId: string): Promise<Task[]> {
  return apiClient.get<Task[]>(`/api/users/${userId}/tasks`)
}
```

---

### Create New Task

**Endpoint**: `POST /api/users/{user_id}/tasks`

**Purpose**: Create a new task for the authenticated user

**Authentication**: Required (JWT token)

**Path Parameters**:
- `user_id` (string): User ID from JWT token

**Request Body**:
```json
{
  "title": "New task title",
  "description": "Optional task description",
  "status": "pending"
}
```

**Request**:
```http
POST /api/users/test-user-123/tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "title": "Call dentist",
  "description": "Schedule annual checkup"
}
```

**Response (201 Created)**:
```json
{
  "id": 3,
  "user_id": "test-user-123",
  "title": "Call dentist",
  "description": "Schedule annual checkup",
  "status": "pending",
  "is_completed": false,
  "due_date": null,
  "created_at": "2026-02-09T15:00:00.000Z",
  "updated_at": "2026-02-09T15:00:00.000Z"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid input (missing title, title too long, etc.)
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: JWT user_id doesn't match URL user_id

**Frontend Usage**:
```typescript
export async function createTask(
  userId: string,
  input: TaskCreateInput
): Promise<Task> {
  return apiClient.post<Task>(`/api/users/${userId}/tasks`, input)
}
```

---

### Get Single Task

**Endpoint**: `GET /api/users/{user_id}/tasks/{task_id}`

**Purpose**: Retrieve details of a specific task

**Authentication**: Required (JWT token)

**Path Parameters**:
- `user_id` (string): User ID from JWT token
- `task_id` (number): Task ID

**Request**:
```http
GET /api/users/test-user-123/tasks/1 HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK)**:
```json
{
  "id": 1,
  "user_id": "test-user-123",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "pending",
  "is_completed": false,
  "due_date": null,
  "created_at": "2026-02-09T14:30:00.000Z",
  "updated_at": "2026-02-09T14:30:00.000Z"
}
```

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Task belongs to different user
- `404 Not Found`: Task doesn't exist

**Frontend Usage**:
```typescript
export async function fetchTask(
  userId: string,
  taskId: number
): Promise<Task> {
  return apiClient.get<Task>(`/api/users/${userId}/tasks/${taskId}`)
}
```

---

### Update Task

**Endpoint**: `PUT /api/users/{user_id}/tasks/{task_id}`

**Purpose**: Update task details (replaces entire task)

**Authentication**: Required (JWT token)

**Path Parameters**:
- `user_id` (string): User ID from JWT token
- `task_id` (number): Task ID

**Request Body**:
```json
{
  "title": "Updated title",
  "description": "Updated description",
  "status": "in_progress"
}
```

**Request**:
```http
PUT /api/users/test-user-123/tasks/1 HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "title": "Buy groceries and cook dinner",
  "description": "Milk, eggs, bread, chicken",
  "status": "in_progress"
}
```

**Response (200 OK)**:
```json
{
  "id": 1,
  "user_id": "test-user-123",
  "title": "Buy groceries and cook dinner",
  "description": "Milk, eggs, bread, chicken",
  "status": "in_progress",
  "is_completed": false,
  "due_date": null,
  "created_at": "2026-02-09T14:30:00.000Z",
  "updated_at": "2026-02-09T16:00:00.000Z"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid input
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Task belongs to different user
- `404 Not Found`: Task doesn't exist

**Frontend Usage**:
```typescript
export async function updateTask(
  userId: string,
  taskId: number,
  input: TaskUpdateInput
): Promise<Task> {
  return apiClient.put<Task>(`/api/users/${userId}/tasks/${taskId}`, input)
}
```

---

### Toggle Task Completion

**Endpoint**: `PATCH /api/users/{user_id}/tasks/{task_id}/complete`

**Purpose**: Toggle task between completed and not completed

**Authentication**: Required (JWT token)

**Path Parameters**:
- `user_id` (string): User ID from JWT token
- `task_id` (number): Task ID

**Request**:
```http
PATCH /api/users/test-user-123/tasks/1/complete HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK)**:
```json
{
  "id": 1,
  "user_id": "test-user-123",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "completed",
  "is_completed": true,
  "due_date": null,
  "created_at": "2026-02-09T14:30:00.000Z",
  "updated_at": "2026-02-09T16:30:00.000Z"
}
```

**Behavior**:
- If `is_completed` is `false`, sets it to `true` and status to `"completed"`
- If `is_completed` is `true`, sets it to `false` and status to `"pending"`

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Task belongs to different user
- `404 Not Found`: Task doesn't exist

**Frontend Usage**:
```typescript
export async function toggleTaskCompletion(
  userId: string,
  taskId: number
): Promise<Task> {
  return apiClient.patch<Task>(
    `/api/users/${userId}/tasks/${taskId}/complete`,
    {}
  )
}
```

---

### Delete Task

**Endpoint**: `DELETE /api/users/{user_id}/tasks/{task_id}`

**Purpose**: Permanently delete a task

**Authentication**: Required (JWT token)

**Path Parameters**:
- `user_id` (string): User ID from JWT token
- `task_id` (number): Task ID

**Request**:
```http
DELETE /api/users/test-user-123/tasks/1 HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (204 No Content)**:
No response body

**Error Responses**:
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Task belongs to different user
- `404 Not Found`: Task doesn't exist

**Frontend Usage**:
```typescript
export async function deleteTask(
  userId: string,
  taskId: number
): Promise<void> {
  await apiClient.delete(`/api/users/${userId}/tasks/${taskId}`)
}
```

---

## Error Response Format

All error responses follow this structure:

```json
{
  "detail": "Human-readable error message"
}
```

**Common Error Messages**:
- `401 Unauthorized`:
  - `"Invalid token"`
  - `"Token expired"`
  - `"Invalid token: missing user claim"`

- `403 Forbidden`:
  - `"Not authorized to access this resource"`

- `404 Not Found`:
  - `"Task not found"`

- `400 Bad Request`:
  - `"Title is required"`
  - `"Title exceeds maximum length"`
  - `"Invalid status value"`

---

## Frontend API Client Implementation

Complete API client with all task operations:

```typescript
// lib/api/tasks.ts
import { apiClient } from "./client"
import type { Task, TaskCreateInput, TaskUpdateInput } from "@/types/task"

export const tasksAPI = {
  // List all tasks for a user
  async list(userId: string): Promise<Task[]> {
    return apiClient.get<Task[]>(`/api/users/${userId}/tasks`)
  },

  // Create a new task
  async create(userId: string, input: TaskCreateInput): Promise<Task> {
    return apiClient.post<Task>(`/api/users/${userId}/tasks`, input)
  },

  // Get single task by ID
  async get(userId: string, taskId: number): Promise<Task> {
    return apiClient.get<Task>(`/api/users/${userId}/tasks/${taskId}`)
  },

  // Update existing task
  async update(
    userId: string,
    taskId: number,
    input: TaskUpdateInput
  ): Promise<Task> {
    return apiClient.put<Task>(`/api/users/${userId}/tasks/${taskId}`, input)
  },

  // Toggle task completion status
  async toggleComplete(userId: string, taskId: number): Promise<Task> {
    return apiClient.patch<Task>(
      `/api/users/${userId}/tasks/${taskId}/complete`,
      {}
    )
  },

  // Delete a task
  async delete(userId: string, taskId: number): Promise<void> {
    await apiClient.delete(`/api/users/${userId}/tasks/${taskId}`)
  },
}
```

---

## Request/Response Examples

### Complete Task Creation Flow

```typescript
// 1. User fills out form
const formData: TaskCreateInput = {
  title: "New task",
  description: "Task description",
}

// 2. Frontend sends request with JWT token automatically attached
const newTask = await tasksAPI.create("user-123", formData)

// 3. Backend validates JWT, creates task, returns response
// 4. Frontend updates UI with new task
setTasks([...tasks, newTask])
```

### Complete Task Update Flow

```typescript
// 1. User edits task
const updatedData: TaskUpdateInput = {
  title: "Updated title",
  status: "in_progress",
}

// 2. Frontend sends PUT request
const updated = await tasksAPI.update("user-123", taskId, updatedData)

// 3. Frontend updates UI
setTasks(tasks.map(t => t.id === taskId ? updated : t))
```

### Error Handling Example

```typescript
// Frontend catches API errors and displays user-friendly messages
try {
  await tasksAPI.create(userId, formData)
  showSuccess("Task created successfully!")
} catch (error) {
  if (error.message.includes("Token expired")) {
    showError("Your session has expired. Please log in again.")
    // API client automatically redirects to /login
  } else if (error.message.includes("Title is required")) {
    showError("Please enter a task title.")
  } else {
    showError("Failed to create task. Please try again.")
  }
}
```

---

## Authentication Flow with API

```
1. User logs in via Better Auth
   ↓
2. Better Auth issues JWT token (includes user_id in "sub" claim)
   ↓
3. Frontend stores token in sessionStorage/cookie
   ↓
4. User navigates to /dashboard/tasks
   ↓
5. Frontend extracts user_id from token
   ↓
6. Frontend calls: GET /api/users/{user_id}/tasks
   ↓
7. API client automatically attaches token: Authorization: Bearer <token>
   ↓
8. Backend validates token, extracts user_id, verifies match
   ↓
9. Backend returns only tasks where task.user_id === token.user_id
   ↓
10. Frontend displays tasks to user
```

---

## Next Steps

With API contracts documented, proceed to:
1. Create quickstart.md with setup instructions
2. Update agent context with technology stack
3. Generate implementation tasks (via /sp.tasks)
