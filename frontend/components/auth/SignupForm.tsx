// components/auth/SignupForm.tsx
// Signup form component with validation

"use client";

import React, { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { signupSchema, type SignupFormData } from "@/lib/utils/validation";
import { authClient } from "@/lib/auth/authClient";
import { showError, showSuccess } from "@/lib/utils/errors";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";

export function SignupForm() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<SignupFormData>({
    resolver: zodResolver(signupSchema),
  });

  const onSubmit = async (data: SignupFormData) => {
    setIsLoading(true);
    try {
      await authClient.signUp({
        email: data.email,
        password: data.password,
      });
      showSuccess("Account created successfully!");
      router.push("/dashboard");
    } catch (error) {
      if (error instanceof Error) {
        showError(error.message);
      } else {
        showError("Failed to create account. Please try again.");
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
        placeholder="Create a strong password"
        error={errors.password?.message}
        disabled={isLoading}
        autoComplete="new-password"
        helperText="Minimum 8 characters with uppercase, lowercase, and number"
      />

      <Input
        {...register("confirmPassword")}
        type="password"
        label="Confirm Password"
        placeholder="Re-enter your password"
        error={errors.confirmPassword?.message}
        disabled={isLoading}
        autoComplete="new-password"
      />

      <Button
        type="submit"
        isLoading={isLoading}
        className="w-full"
      >
        Create Account
      </Button>
    </form>
  );
}
