// types/task.ts
// Task entity types

export type TaskStatus = "pending" | "in_progress" | "completed";

export interface Task {
  id: number;                    // Unique task ID (backend-generated)
  user_id: string;               // Owner user ID (matches User.id)
  title: string;                 // Task title (1-200 characters)
  description: string | null;    // Task description (optional, max 1000 chars)
  status: TaskStatus;            // Current task status
  is_completed: boolean;         // Completion flag (true if status === "completed")
  due_date: string | null;       // Optional due date (ISO 8601 format)
  created_at: string;            // Creation timestamp (ISO 8601)
  updated_at: string;            // Last update timestamp (ISO 8601)
}

export interface TaskCreateInput {
  title: string;                 // Required: task title
  description?: string;          // Optional: task description
  status?: TaskStatus;           // Optional: initial status (defaults to "pending")
  due_date?: string;             // Optional: due date (ISO 8601)
}

export interface TaskUpdateInput {
  title?: string;                // Optional: updated title
  description?: string;          // Optional: updated description
  status?: TaskStatus;           // Optional: updated status
  due_date?: string | null;      // Optional: updated due date (null to clear)
}
