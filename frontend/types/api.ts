// types/api.ts
// API response types

import { Task } from "./task";
import { User } from "./user";

export interface APIError {
  message: string;               // Human-readable error message
  detail?: string;               // Optional additional error details
  status: number;                // HTTP status code (400, 401, 403, 404, 500)
}

export interface TaskListResponse {
  tasks: Task[];                 // Array of tasks (may be empty)
  count: number;                 // Total task count
}

export interface TaskResponse {
  task: Task;                    // Single task object
}

export interface AuthResponse {
  user: User;                    // Authenticated user data
  token: string;                 // JWT token
  expiresAt: number;             // Token expiration timestamp
}
