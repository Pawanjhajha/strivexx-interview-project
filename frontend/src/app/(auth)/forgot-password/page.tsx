"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { Alert } from "@/components/alert";
import { AuthCard } from "@/components/auth-card";
import { FormField } from "@/components/form-field";
import { SubmitButton } from "@/components/submit-button";
import { describeError } from "@/lib/api";
import { authApi } from "@/lib/auth-api";
import { type ForgotPasswordValues, forgotPasswordSchema } from "@/lib/validation";

export default function ForgotPasswordPage() {
  const [formError, setFormError] = useState<string | null>(null);
  const [confirmation, setConfirmation] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ForgotPasswordValues>({ resolver: zodResolver(forgotPasswordSchema) });

  async function onSubmit(values: ForgotPasswordValues) {
    setFormError(null);
    try {
      const { message } = await authApi.forgotPassword(values.email);
      setConfirmation(message);
    } catch (error) {
      setFormError(describeError(error));
    }
  }

  return (
    <AuthCard
      title="Forgot password"
      subtitle="Enter your email and we will send you a reset link."
      footer={<Link href="/login">Back to sign in</Link>}
    >
      {confirmation ? (
        <Alert variant="success">{confirmation}</Alert>
      ) : (
        <form className="stack" onSubmit={handleSubmit(onSubmit)} noValidate>
          {formError ? <Alert variant="error">{formError}</Alert> : null}
          <FormField
            label="Email"
            type="email"
            autoComplete="email"
            error={errors.email?.message}
            {...register("email")}
          />
          <SubmitButton loading={isSubmitting} loadingLabel="Sending…">
            Send reset link
          </SubmitButton>
        </form>
      )}
    </AuthCard>
  );
}
