"use client";

import { useEffect, useState } from "react";

import { Alert } from "@/components/alert";
import { Spinner } from "@/components/spinner";
import { ApiError, describeError } from "@/lib/api";
import { authApi } from "@/lib/auth-api";
import { formatDateTime } from "@/lib/format";
import type { Dashboard } from "@/lib/types";
import { useAuthStore } from "@/store/auth-store";

type State =
  | { kind: "loading" }
  | { kind: "ready"; data: Dashboard }
  | { kind: "locked" }
  | { kind: "failed"; message: string };

export default function DashboardPage() {
  const user = useAuthStore((state) => state.user);
  const [state, setState] = useState<State>({ kind: "loading" });

  useEffect(() => {
    let cancelled = false;
    authApi
      .dashboard()
      .then((data) => !cancelled && setState({ kind: "ready", data }))
      .catch((error: unknown) => {
        if (cancelled) return;
        if (error instanceof ApiError && error.code === "email_not_verified") {
          setState({ kind: "locked" });
        } else {
          setState({ kind: "failed", message: describeError(error) });
        }
      });
    return () => {
      cancelled = true;
    };
  }, [user?.email_verified]);

  return (
    <>
      <section>
        <h1>Welcome, {user?.name}</h1>
        <p className="muted">Here is a summary of your account.</p>
      </section>

      {state.kind === "loading" ? (
        <div className="center">
          <Spinner large />
        </div>
      ) : null}
      {state.kind === "locked" ? (
        <Alert variant="warning">Verify your email address to unlock your dashboard.</Alert>
      ) : null}
      {state.kind === "failed" ? <Alert variant="error">{state.message}</Alert> : null}
      {state.kind === "ready" ? (
        <div className="grid-3">
          <div className="card">
            <p className="muted">Active sessions</p>
            <p className="stat-value">{state.data.active_sessions}</p>
          </div>
          <div className="card">
            <p className="muted">Last sign in</p>
            <p className="stat-value" style={{ fontSize: "1.1rem" }}>
              {state.data.last_login_at ? formatDateTime(state.data.last_login_at) : "—"}
            </p>
          </div>
        </div>
      ) : null}
    </>
  );
}
