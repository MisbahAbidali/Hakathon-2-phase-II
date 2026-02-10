// app/page.tsx
// Home page with authentication redirect

"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { authClient } from "@/lib/auth/authClient";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";

export default function HomePage() {
  const router = useRouter();

  useEffect(() => {
    const session = authClient.getSession();
    if (session) {
      router.push("/dashboard");
    }
  }, [router]);

  // Check if already authenticated
  const session = authClient.getSession();
  if (session) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-primary-50 to-primary-100 p-4">
      <div className="max-w-md w-full bg-white rounded-2xl shadow-xl p-8">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Todo App</h1>
          <p className="text-gray-600">Manage your tasks efficiently</p>
        </div>

        <div className="space-y-4">
          <Link href="/login">
            <button className="w-full bg-primary-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-primary-700 transition-colors duration-200">
              Sign In
            </button>
          </Link>

          <Link href="/signup">
            <button className="w-full bg-white text-primary-600 px-6 py-3 rounded-lg font-medium border-2 border-primary-600 hover:bg-primary-50 transition-colors duration-200">
              Create Account
            </button>
          </Link>
        </div>

        <div className="mt-8 text-center text-sm text-gray-500">
          <p>Secure authentication with JWT tokens</p>
        </div>
      </div>
    </div>
  );
}
