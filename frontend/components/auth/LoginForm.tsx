// components/auth/LoginForm.tsx
// Login form component with validation

"use client";

import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { loginSchema, type LoginFormData } from "@/lib/utils/validation";
import { authClient } from "@/lib/auth/authClient";
import { showError, showSuccess } from "@/lib/utils/errors";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";

export function LoginForm() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (data: LoginFormData) => {
    setIsLoading(true);
    try {
      await authClient.signIn(data);
      showSuccess("Login successful!");
      router.push("/dashboard");
    } catch (error) {
      if (error instanceof Error) {
        showError(error.message);
      } else {
        showError("Invalid email or password. Please try again.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      <Input
        {...register("email")}
        type="email"
        label="Email"
        placeholder="you@example.com"
        error={errors.email?.message}
        disabled={isLoading}
        autoComplete="email"
      />

      <Input
        {...register("password")}
        type="password"
        label="Password"
        placeholder="Enter your password"
        error={errors.password?.message}
        disabled={isLoading}
        autoComplete="current-password"
      />

      <Button
        type="submit"
        isLoading={isLoading}
        className="w-full"
      >
        Sign In
      </Button>
    </form>
  );
}
