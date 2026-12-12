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
import { type RegisterValues, registerSchema } from "@/lib/validation";

export default function RegisterPage() {
  const [formError, setFormError] = useState<string | null>(null);
  const [registeredEmail, setRegisteredEmail] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterValues>({ resolver: zodResolver(registerSchema) });

  async function onSubmit(values: RegisterValues) {
    setFormError(null);
    try {
      const user = await authApi.register(values.name, values.email, values.password);
      setRegisteredEmail(user.email);
    } catch (error) {
      setFormError(describeError(error));
    }
  }

  if (registeredEmail) {
    return (
      <AuthCard title="Check your inbox">
        <Alert variant="success">
          Account created. We sent a verification link to {registeredEmail}.
        </Alert>
        <Link className="button" href="/login">
          Continue to sign in
        </Link>
      </AuthCard>
    );
  }

  return (
    <AuthCard
      title="Create your account"
      footer={
        <>
          Already registered? <Link href="/login">Sign in</Link>
        </>
      }
    >
      <form className="stack" onSubmit={handleSubmit(onSubmit)} noValidate>
        {formError ? <Alert variant="error">{formError}</Alert> : null}
        <FormField
          label="Name"
          autoComplete="name"
          error={errors.name?.message}
          {...register("name")}
        />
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
          autoComplete="new-password"
          error={errors.password?.message}
          {...register("password")}
        />
        <FormField
          label="Confirm password"
          type="password"
          autoComplete="new-password"
          error={errors.confirmPassword?.message}
          {...register("confirmPassword")}
        />
        <SubmitButton loading={isSubmitting} loadingLabel="Creating account…">
          Create account
        </SubmitButton>
      </form>
    </AuthCard>
  );
}
