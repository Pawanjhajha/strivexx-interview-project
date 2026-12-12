"use client";

import { useState } from "react";

import { describeError } from "@/lib/api";
import { authApi } from "@/lib/auth-api";
import { useAuthStore } from "@/store/auth-store";

import { Alert } from "./alert";

type ResendState = { kind: "idle" | "sending" } | { kind: "sent" | "failed"; message: string };

export function VerifyEmailBanner() {
  const user = useAuthStore((state) => state.user);
  const [state, setState] = useState<ResendState>({ kind: "idle" });

  if (!user || user.email_verified) return null;

  async function resend() {
    setState({ kind: "sending" });
    try {
      const { message } = await authApi.resendVerification();
      setState({ kind: "sent", message });
    } catch (error) {
      setState({ kind: "failed", message: describeError(error) });
    }
  }

  return (
    <Alert variant="warning">
      <div className="row">
        <span>Your email address is not verified yet. Some features are unavailable.</span>
        <button
          type="button"
          className="button secondary"
          onClick={() => void resend()}
          disabled={state.kind === "sending"}
        >
          {state.kind === "sending" ? "Sending…" : "Resend verification email"}
        </button>
        {state.kind === "sent" || state.kind === "failed" ? <span>{state.message}</span> : null}
      </div>
    </Alert>
  );
}
