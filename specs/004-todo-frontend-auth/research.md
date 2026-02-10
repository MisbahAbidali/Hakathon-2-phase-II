# Research: Todo Frontend with Better Auth

**Feature**: 004-todo-frontend-auth
**Date**: 2026-02-09
**Purpose**: Resolve technical unknowns and establish implementation patterns

## Research Areas

### 1. Better Auth Integration with Next.js 16+ App Router

**Decision**: Use Better Auth with JWT token strategy for authentication state management

**Rationale**:
- Better Auth provides first-class Next.js App Router support with server components
- JWT tokens align with backend authentication (specs/003-task-api-jwt uses JWT validation)
- Better Auth handles token lifecycle, refresh, and session persistence automatically
- Supports both client-side and server-side authentication checks

**Implementation Pattern**:
```typescript
// lib/auth/better-auth.ts
import { createAuthClient } from "better-auth/client"

export const authClient = createAuthClient({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
  secret: process.env.BETTER_AUTH_SECRET,
  session: {
    cookieName: "todo-session",
    maxAge: 60 * 60, // 1 hour
  },
})

// Custom hooks
export function useUser() {
  return authClient.useSession()
}

export function useAuth() {
  return {
    signIn: authClient.signIn,
    signUp: authClient.signUp,
    signOut: authClient.signOut,
  }
}
```

**Alternatives Considered**:
- **NextAuth.js**: More feature-rich but heavier; Better Auth is lighter and simpler for JWT-only use case
- **Custom JWT handling**: Would require manual token refresh, expiration handling, and session management; reinventing what Better Auth provides
- **Clerk/Auth0**: Third-party SaaS requires external dependencies and network calls; Better Auth runs client-side

**References**:
- Better Auth docs: https://www.better-auth.com/docs/introduction
- Next.js App Router auth patterns: https://nextjs.org/docs/app/building-your-application/authentication

---

### 2. API Client Architecture with Automatic JWT Attachment

**Decision**: Centralized API client using `fetch` with request/response interceptors

**Rationale**:
- Native `fetch` API available in modern browsers and Next.js runtime
- Interceptors allow automatic JWT token attachment to all requests
- Centralized error handling for 401/403 responses
- No additional HTTP client library dependencies (axios, ky)

**Implementation Pattern**:
```typescript
// lib/api/client.ts
import { authClient } from "@/lib/auth/better-auth"

class APIClient {
  private baseURL: string

  constructor() {
    this.baseURL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
  }

  private async getToken(): Promise<string | null> {
    const session = await authClient.getSession()
    return session?.token || null
  }

  async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const token = await this.getToken()

    const headers: HeadersInit = {
      "Content-Type": "application/json",
      ...options.headers,
    }

    if (token) {
      headers["Authorization"] = `Bearer ${token}`
    }

    const response = await fetch(`${this.baseURL}${endpoint}`, {
      ...options,
      headers,
    })

    // Handle 401 - redirect to login
    if (response.status === 401) {
      await authClient.signOut()
      window.location.href = "/login"
      throw new Error("Session expired")
    }

    // Handle 403 - forbidden
    if (response.status === 403) {
      throw new Error("You don't have permission to access this resource")
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ message: "Request failed" }))
      throw new Error(error.message || `HTTP ${response.status}`)
    }

    return response.json()
  }

  get<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, { method: "GET" })
  }

  post<T>(endpoint: string, data: any): Promise<T> {
    return this.request<T>(endpoint, {
      method: "POST",
      body: JSON.stringify(data),
    })
  }

  put<T>(endpoint: string, data: any): Promise<T> {
    return this.request<T>(endpoint, {
      method: "PUT",
      body: JSON.stringify(data),
    })
  }

  patch<T>(endpoint: string, data: any): Promise<T> {
    return this.request<T>(endpoint, {
      method: "PATCH",
      body: JSON.stringify(data),
    })
  }

  delete<T>(endpoint: string): Promise<T> {
    return this.request<T>(endpoint, { method: "DELETE" })
  }
}

export const apiClient = new APIClient()
```

**Alternatives Considered**:
- **axios**: Popular but adds 13KB+ to bundle; native fetch is sufficient
- **SWR/React Query**: Great for caching but adds complexity; start simple with direct API calls
- **tRPC**: Type-safe but requires backend changes; backend API already exists as REST

---

### 3. Protected Route Implementation

**Decision**: Use middleware for authentication checks with App Router layout guards

**Rationale**:
- Next.js middleware runs before page renders, enabling server-side auth checks
- Layout components can enforce authentication at the route level
- Reduces client-side flashing of protected content
- Centralized authentication logic

**Implementation Pattern**:
```typescript
// middleware.ts (root level)
import { NextResponse } from "next/server"
import type { NextRequest } from "next/server"

export function middleware(request: NextRequest) {
  const token = request.cookies.get("todo-session")?.value
  const { pathname } = request.nextUrl

  // Protected routes
  const protectedRoutes = ["/dashboard"]
  const isProtectedRoute = protectedRoutes.some(route =>
    pathname.startsWith(route)
  )

  // Redirect to login if accessing protected route without token
  if (isProtectedRoute && !token) {
    return NextResponse.redirect(new URL("/login", request.url))
  }

  // Redirect to dashboard if accessing auth pages with valid token
  const authRoutes = ["/login", "/signup"]
  const isAuthRoute = authRoutes.includes(pathname)
  if (isAuthRoute && token) {
    return NextResponse.redirect(new URL("/dashboard", request.url))
  }

  return NextResponse.next()
}

export const config = {
  matcher: ["/dashboard/:path*", "/login", "/signup"],
}
```

**Alternatives Considered**:
- **Client-side only guards**: Would cause content flashing before redirect
- **Server components only**: Middleware provides better UX with instant redirects
- **Higher-order components (HOCs)**: More boilerplate than layout-based guards

---

### 4. Form Validation Strategy

**Decision**: Client-side validation with React Hook Form + Zod schemas

**Rationale**:
- React Hook Form provides performant form state management
- Zod schemas enable type-safe validation with TypeScript inference
- Client-side validation provides instant feedback (UX requirement from spec)
- Server-side validation still enforced by backend (defense in depth)

**Implementation Pattern**:
```typescript
// lib/utils/validation.ts
import { z } from "zod"

export const signupSchema = z.object({
  email: z.string().email("Invalid email address"),
  password: z
    .string()
    .min(8, "Password must be at least 8 characters")
    .regex(/[A-Z]/, "Password must contain an uppercase letter")
    .regex(/[a-z]/, "Password must contain a lowercase letter")
    .regex(/[0-9]/, "Password must contain a number"),
})

export const taskSchema = z.object({
  title: z.string().min(1, "Title is required").max(200, "Title too long"),
  description: z.string().max(1000, "Description too long").optional(),
  status: z.enum(["pending", "in_progress", "completed"]).optional(),
})

export type SignupInput = z.infer<typeof signupSchema>
export type TaskInput = z.infer<typeof taskSchema>
```

**Alternatives Considered**:
- **Yup**: Similar to Zod but less TypeScript-friendly
- **Custom validation**: Reinventing the wheel; Zod provides type safety
- **HTML5 validation only**: Insufficient for complex rules (password strength)

---

### 5. State Management Approach

**Decision**: React hooks + Context API for auth state, direct API calls for tasks

**Rationale**:
- Auth state is global (Better Auth provides context)
- Task state is local to dashboard pages (no need for global state)
- Avoids complexity of Redux/Zustand for simple CRUD operations
- Server is source of truth (tasks refetched after mutations)

**Implementation Pattern**:
```typescript
// Task management in page component
"use client"

import { useState, useEffect } from "react"
import { apiClient } from "@/lib/api/client"
import type { Task } from "@/types/task"

export default function TasksPage() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchTasks()
  }, [])

  async function fetchTasks() {
    try {
      setLoading(true)
      const userId = await getUserIdFromToken() // from auth context
      const data = await apiClient.get<Task[]>(`/api/users/${userId}/tasks`)
      setTasks(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function createTask(input: TaskInput) {
    const userId = await getUserIdFromToken()
    const newTask = await apiClient.post(`/api/users/${userId}/tasks`, input)
    setTasks([...tasks, newTask])
  }

  // ... delete, update handlers
}
```

**Alternatives Considered**:
- **Redux Toolkit**: Overkill for simple CRUD; adds boilerplate
- **Zustand**: Lightweight but still unnecessary for local state
- **SWR/React Query**: Adds caching complexity; may consider in future

---

### 6. Error Handling and User Feedback

**Decision**: Toast notifications for actions, inline errors for forms

**Rationale**:
- Toast notifications provide non-blocking feedback for async operations
- Inline form errors provide immediate validation feedback
- Error boundary catches unexpected React errors
- Consistent error messaging across the application

**Implementation Pattern**:
```typescript
// components/ui/Toast.tsx (using react-hot-toast)
import toast from "react-hot-toast"

export const showSuccess = (message: string) => {
  toast.success(message, { duration: 3000 })
}

export const showError = (error: Error | string) => {
  const message = typeof error === "string" ? error : error.message
  toast.error(message, { duration: 5000 })
}

// Usage in components
try {
  await createTask(formData)
  showSuccess("Task created successfully!")
} catch (error) {
  showError(error)
}
```

**Alternatives Considered**:
- **Modal dialogs for errors**: Too intrusive for common errors
- **Custom toast implementation**: react-hot-toast is battle-tested
- **No error feedback**: Poor UX (requirement from spec: user-friendly errors)

---

### 7. Styling Approach

**Decision**: Tailwind CSS for utility-first styling

**Rationale**:
- Rapid development with utility classes
- Responsive design built-in (mobile and desktop requirement from spec)
- No runtime CSS-in-JS overhead
- Next.js has first-class Tailwind support

**Implementation Pattern**:
```typescript
// components/tasks/TaskItem.tsx
export function TaskItem({ task, onDelete, onToggle }: TaskItemProps) {
  return (
    <div className="flex items-center justify-between p-4 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow">
      <div className="flex-1">
        <h3 className="text-lg font-semibold text-gray-900">{task.title}</h3>
        <p className="text-sm text-gray-600 mt-1">{task.description}</p>
      </div>
      <div className="flex gap-2 ml-4">
        <button
          onClick={() => onToggle(task.id)}
          className="px-3 py-1 text-sm rounded bg-blue-500 text-white hover:bg-blue-600"
        >
          {task.is_completed ? "Undo" : "Complete"}
        </button>
        <button
          onClick={() => onDelete(task.id)}
          className="px-3 py-1 text-sm rounded bg-red-500 text-white hover:bg-red-600"
        >
          Delete
        </button>
      </div>
    </div>
  )
}
```

**Alternatives Considered**:
- **CSS Modules**: More verbose, less rapid development
- **Styled Components**: Runtime overhead, SSR complexity
- **Plain CSS**: Harder to maintain, no built-in responsive utilities

---

### 8. Testing Strategy

**Decision**: Jest + React Testing Library for components, Playwright for E2E

**Rationale**:
- React Testing Library encourages testing user behavior, not implementation
- Jest is standard for Next.js projects
- Playwright provides reliable E2E tests for auth flows
- Focus on critical paths (auth, task CRUD)

**Implementation Pattern**:
```typescript
// __tests__/components/auth/LoginForm.test.tsx
import { render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { LoginForm } from "@/components/auth/LoginForm"

describe("LoginForm", () => {
  it("displays validation errors for invalid input", async () => {
    const onSubmit = jest.fn()
    render(<LoginForm onSubmit={onSubmit} />)

    const submitButton = screen.getByRole("button", { name: /log in/i })
    await userEvent.click(submitButton)

    expect(await screen.findByText("Invalid email address")).toBeInTheDocument()
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it("submits form with valid input", async () => {
    const onSubmit = jest.fn()
    render(<LoginForm onSubmit={onSubmit} />)

    await userEvent.type(screen.getByLabelText(/email/i), "test@example.com")
    await userEvent.type(screen.getByLabelText(/password/i), "Password123!")
    await userEvent.click(screen.getByRole("button", { name: /log in/i }))

    await waitFor(() => {
      expect(onSubmit).toHaveBeenCalledWith({
        email: "test@example.com",
        password: "Password123!",
      })
    })
  })
})
```

**Alternatives Considered**:
- **Cypress**: Similar to Playwright but slower and more resource-intensive
- **Enzyme**: Outdated, focuses on implementation details
- **No testing**: Violates constitution requirement for quality

---

## Technology Stack Summary

| Category | Technology | Version | Rationale |
|----------|-----------|---------|-----------|
| Framework | Next.js | 16+ | App Router, server components, file-based routing |
| Language | TypeScript | 5.x | Type safety, better DX, catches errors at compile time |
| Authentication | Better Auth | Latest | JWT session management, Next.js integration |
| HTTP Client | Native Fetch | Built-in | No extra dependencies, modern browser support |
| Forms | React Hook Form | 7.x | Performant, minimal re-renders |
| Validation | Zod | 3.x | Type-safe schemas, TypeScript inference |
| Styling | Tailwind CSS | 3.x | Utility-first, responsive, Next.js integration |
| UI Notifications | react-hot-toast | 2.x | Lightweight, accessible toast notifications |
| Testing (Unit) | Jest + RTL | Latest | Standard Next.js testing setup |
| Testing (E2E) | Playwright | Latest | Reliable, fast, cross-browser |

---

## Open Questions Resolved

1. **Q: How to handle JWT token storage?**
   - A: Better Auth manages token storage in httpOnly cookies (secure) or sessionStorage (development)

2. **Q: How to prevent token exposure in browser?**
   - A: BETTER_AUTH_SECRET stays on client for session management; JWT_SECRET (signing) stays on backend only

3. **Q: How to handle token expiration mid-session?**
   - A: API client intercepts 401 responses, triggers logout, redirects to login page

4. **Q: How to ensure session persistence across page refreshes?**
   - A: Better Auth automatically restores session from stored token on page load

5. **Q: How to handle backend API errors gracefully?**
   - A: Centralized error handling in API client + toast notifications for user feedback

---

## Next Steps

All technical unknowns resolved. Ready for Phase 1: Design & Contracts.

- ✅ Authentication strategy defined (Better Auth + JWT)
- ✅ API client architecture designed
- ✅ Protected route pattern established
- ✅ Form validation approach selected
- ✅ State management strategy determined
- ✅ Error handling pattern defined
- ✅ Styling framework chosen
- ✅ Testing strategy outlined

Proceed to generate:
1. data-model.md (frontend entity types)
2. contracts/ (API endpoint specifications from backend)
3. quickstart.md (setup and run instructions)
