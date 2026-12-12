"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { describeError } from "@/lib/api";
import { safeRedirectTarget } from "@/lib/navigation";
import { type LoginValues, loginSchema } from "@/lib/validation";
import { useAuthStore } from "@/store/auth-store";

import { Alert } from "./alert";
import { AuthCard } from "./auth-card";
import { FormField } from "./form-field";
import { SubmitButton } from "./submit-button";

export function LoginForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const login = useAuthStore((state) => state.login);
  const [formError, setFormError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginValues>({ resolver: zodResolver(loginSchema) });

  async function onSubmit(values: LoginValues) {
    setFormError(null);
    try {
      await login(values.email, values.password);
      router.replace(safeRedirectTarget(searchParams.get("next")));
    } catch (error) {
      setFormError(describeError(error));
    }
  }

  return (
    <AuthCard
      title="Sign in"
      subtitle="Welcome back. Enter your details to continue."
      footer={
        <>
          No account? <Link href="/register">Create one</Link>
        </>
      }
    >
      <form className="stack" onSubmit={handleSubmit(onSubmit)} noValidate>
        {formError ? <Alert variant="error">{formError}</Alert> : null}
        <FormField
          label="Email"
          type="email"
          autoComplete="email"
          error={errors.email?.message}
          {...register("email")}
        />
        <FormField
          label="Password"
          type="password"
          autoComplete="current-password"
          error={errors.password?.message}
          {...register("password")}
        />
        <SubmitButton loading={isSubmitting} loadingLabel="Signing in…">
          Sign in
        </SubmitButton>
        <Link href="/forgot-password">Forgot your password?</Link>
      </form>
    </AuthCard>
  );
}
