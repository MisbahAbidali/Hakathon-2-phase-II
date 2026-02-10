// app/dashboard/page.tsx
// Dashboard home page

"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth/hooks";
import { Button } from "@/components/ui/Button";

export default function DashboardPage() {
  const { user } = useAuth();

  return (
    <div className="space-y-8">
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Welcome back{user?.email ? `, ${user.email.split('@')[0]}` : ''}!
        </h1>
        <p className="text-gray-600 mb-6">
          Manage your tasks and stay organized
        </p>

        <Link href="/dashboard/tasks">
          <Button variant="primary" size="lg">
            View My Tasks
          </Button>
        </Link>
      </div>

      <div className="grid md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Quick Access</h3>
          <p className="text-gray-600 text-sm mb-4">
            Jump to your tasks and start managing them
          </p>
          <Link href="/dashboard/tasks">
            <Button variant="secondary" size="sm" className="w-full">
              Go to Tasks
            </Button>
          </Link>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Secure</h3>
          <p className="text-gray-600 text-sm">
            Your tasks are protected with JWT authentication
          </p>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Organized</h3>
          <p className="text-gray-600 text-sm">
            Keep track of pending, in progress, and completed tasks
          </p>
        </div>
      </div>
    </div>
  );
}
