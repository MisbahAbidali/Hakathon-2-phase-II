// components/tasks/TaskItem.tsx
// Individual task component

"use client";

import { Task } from "@/types/task";
import { Button } from "@/components/ui/Button";

interface TaskItemProps {
  task: Task;
  onEdit: (task: Task) => void;
  onDelete: (taskId: number) => void;
  onToggleComplete: (taskId: number) => void;
  isLoading?: boolean;
}

export function TaskItem({
  task,
  onEdit,
  onDelete,
  onToggleComplete,
  isLoading = false,
}: TaskItemProps) {
  const statusColors = {
    pending: "bg-yellow-100 text-yellow-800",
    in_progress: "bg-blue-100 text-blue-800",
    completed: "bg-green-100 text-green-800",
  };

  const statusLabels = {
    pending: "Pending",
    in_progress: "In Progress",
    completed: "Completed",
  };

  return (
    <div className={`bg-white rounded-lg shadow-sm border border-gray-200 p-6 ${task.is_completed ? 'opacity-75' : ''}`}>
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <h3 className={`text-lg font-semibold text-gray-900 mb-2 ${task.is_completed ? 'line-through' : ''}`}>
            {task.title}
          </h3>
          {task.description && (
            <p className="text-gray-600 text-sm mb-3">{task.description}</p>
          )}
          <div className="flex items-center space-x-2">
            <span className={`px-2 py-1 rounded text-xs font-medium ${statusColors[task.status]}`}>
              {statusLabels[task.status]}
            </span>
            {task.due_date && (
              <span className="text-xs text-gray-500">
                Due: {new Date(task.due_date).toLocaleDateString()}
              </span>
            )}
          </div>
        </div>
      </div>

      <div className="flex items-center space-x-2">
        <Button
          size="sm"
          variant={task.is_completed ? "secondary" : "primary"}
          onClick={() => onToggleComplete(task.id)}
          disabled={isLoading}
        >
          {task.is_completed ? "Undo" : "Complete"}
        </Button>
        <Button
          size="sm"
          variant="ghost"
          onClick={() => onEdit(task)}
          disabled={isLoading}
        >
          Edit
        </Button>
        <Button
          size="sm"
          variant="danger"
          onClick={() => {
            if (window.confirm("Are you sure you want to delete this task?")) {
              onDelete(task.id);
            }
          }}
          disabled={isLoading}
        >
          Delete
        </Button>
      </div>
    </div>
  );
}
