"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { describeError } from "@/lib/api";
import { authApi } from "@/lib/auth-api";
import { type ResetPasswordValues, resetPasswordSchema } from "@/lib/validation";

import { Alert } from "./alert";
import { AuthCard } from "./auth-card";
import { FormField } from "./form-field";
import { SubmitButton } from "./submit-button";

export function ResetPasswordForm() {
  const token = useSearchParams().get("token");
  const [formError, setFormError] = useState<string | null>(null);
  const [done, setDone] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ResetPasswordValues>({ resolver: zodResolver(resetPasswordSchema) });

  async function onSubmit(values: ResetPasswordValues) {
    if (!token) return;
    setFormError(null);
    try {
      await authApi.resetPassword(token, values.password);
      setDone(true);
    } catch (error) {
      setFormError(describeError(error));
    }
  }

  if (!token) {
    return (
      <AuthCard title="Reset password" footer={<Link href="/forgot-password">Request a new link</Link>}>
        <Alert variant="error">This reset link is invalid.</Alert>
      </AuthCard>
    );
  }

  if (done) {
    return (
      <AuthCard title="Password updated">
        <Alert variant="success">Your password has been changed. Sign in with your new password.</Alert>
        <Link className="button" href="/login">
          Go to sign in
        </Link>
      </AuthCard>
    );
  }

  return (
    <AuthCard title="Choose a new password">
      <form className="stack" onSubmit={handleSubmit(onSubmit)} noValidate>
        {formError ? <Alert variant="error">{formError}</Alert> : null}
        <FormField
          label="New password"
          type="password"
          autoComplete="new-password"
          error={errors.password?.message}
          {...register("password")}
        />
        <FormField
          label="Confirm new password"
          type="password"
          autoComplete="new-password"
          error={errors.confirmPassword?.message}
          {...register("confirmPassword")}
        />
        <SubmitButton loading={isSubmitting} loadingLabel="Updating…">
          Update password
        </SubmitButton>
      </form>
    </AuthCard>
  );
}
