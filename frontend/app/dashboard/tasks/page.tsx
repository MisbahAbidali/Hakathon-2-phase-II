// app/dashboard/tasks/page.tsx
// Task management page with CRUD operations

"use client";

import { useState, useEffect } from "react";
import { useAuth } from "@/lib/auth/hooks";
import { tasksAPI } from "@/lib/api/tasks";
import { Task, TaskCreateInput, TaskUpdateInput } from "@/types/task";
import { TaskItem } from "@/components/tasks/TaskItem";
import { TaskForm } from "@/components/tasks/TaskForm";
import { Button } from "@/components/ui/Button";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";
import { ErrorMessage } from "@/components/ui/ErrorMessage";
import { showSuccess, showError } from "@/lib/utils/errors";
import type { TaskFormData } from "@/lib/utils/validation";

export default function TasksPage() {
  const { user } = useAuth();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [actionLoading, setActionLoading] = useState(false);

  // Fetch tasks on mount
  useEffect(() => {
    if (user) {
      fetchTasks();
    }
  }, [user]);

  const fetchTasks = async () => {
    if (!user) return;

    setIsLoading(true);
    setError(null);
    try {
      const fetchedTasks = await tasksAPI.list(user.id);
      setTasks(fetchedTasks);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load tasks";
      setError(message);
      showError(message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreateTask = async (data: TaskFormData) => {
    if (!user) return;

    setActionLoading(true);
    try {
      const input: TaskCreateInput = {
        title: data.title,
        description: data.description || undefined,
        status: data.status,
        due_date: data.due_date || undefined,
      };

      const newTask = await tasksAPI.create(user.id, input);
      setTasks([newTask, ...tasks]);
      setShowCreateForm(false);
      showSuccess("Task created successfully!");
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to create task";
      showError(message);
    } finally {
      setActionLoading(false);
    }
  };

  const handleUpdateTask = async (data: TaskFormData) => {
    if (!user || !editingTask) return;

    setActionLoading(true);
    try {
      const input: TaskUpdateInput = {
        title: data.title,
        description: data.description || undefined,
        status: data.status,
        due_date: data.due_date || undefined,
      };

      const updatedTask = await tasksAPI.update(user.id, editingTask.id, input);
      setTasks(tasks.map((t) => (t.id === updatedTask.id ? updatedTask : t)));
      setEditingTask(null);
      showSuccess("Task updated successfully!");
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to update task";
      showError(message);
    } finally {
      setActionLoading(false);
    }
  };

  const handleToggleComplete = async (taskId: number) => {
    if (!user) return;

    setActionLoading(true);
    try {
      const updatedTask = await tasksAPI.toggleComplete(user.id, taskId);
      setTasks(tasks.map((t) => (t.id === updatedTask.id ? updatedTask : t)));
      showSuccess(
        updatedTask.is_completed ? "Task marked as complete!" : "Task marked as incomplete"
      );
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to toggle task completion";
      showError(message);
    } finally {
      setActionLoading(false);
    }
  };

  const handleDeleteTask = async (taskId: number) => {
    if (!user) return;

    setActionLoading(true);
    try {
      await tasksAPI.delete(user.id, taskId);
      setTasks(tasks.filter((t) => t.id !== taskId));
      showSuccess("Task deleted successfully!");
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to delete task";
      showError(message);
    } finally {
      setActionLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">My Tasks</h1>
          <p className="text-gray-600 mt-1">
            {tasks.length} {tasks.length === 1 ? "task" : "tasks"}
          </p>
        </div>
        {!showCreateForm && !editingTask && (
          <Button onClick={() => setShowCreateForm(true)}>Create Task</Button>
        )}
      </div>

      {error && <ErrorMessage message={error} />}

      {showCreateForm && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Create New Task</h2>
          <TaskForm
            onSubmit={handleCreateTask}
            onCancel={() => setShowCreateForm(false)}
            isLoading={actionLoading}
          />
        </div>
      )}

      {editingTask && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Edit Task</h2>
          <TaskForm
            task={editingTask}
            onSubmit={handleUpdateTask}
            onCancel={() => setEditingTask(null)}
            isLoading={actionLoading}
          />
        </div>
      )}

      {tasks.length === 0 && !showCreateForm ? (
        <div className="text-center py-12 bg-white rounded-lg shadow-sm border border-gray-200">
          <p className="text-gray-500 mb-4">No tasks yet. Create your first task to get started!</p>
          <Button onClick={() => setShowCreateForm(true)}>Create Your First Task</Button>
        </div>
      ) : (
        <div className="space-y-4">
          {tasks.map((task) => (
            <TaskItem
              key={task.id}
              task={task}
              onEdit={setEditingTask}
              onDelete={handleDeleteTask}
              onToggleComplete={handleToggleComplete}
              isLoading={actionLoading}
            />
          ))}
        </div>
      )}
    </div>
  );
}
