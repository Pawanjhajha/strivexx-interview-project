"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { describeError } from "@/lib/api";
import { authApi } from "@/lib/auth-api";

import { Alert } from "./alert";
import { AuthCard } from "./auth-card";
import { Spinner } from "./spinner";

type Status = { kind: "pending" } | { kind: "verified" } | { kind: "failed"; message: string };

export function VerifyEmailStatus() {
  const token = useSearchParams().get("token");
  const started = useRef(false);
  const [status, setStatus] = useState<Status>(
    token ? { kind: "pending" } : { kind: "failed", message: "This verification link is invalid." },
  );

  useEffect(() => {
    if (!token || started.current) return;
    started.current = true;
    authApi
      .verifyEmail(token)
      .then(() => setStatus({ kind: "verified" }))
      .catch((error: unknown) => setStatus({ kind: "failed", message: describeError(error) }));
  }, [token]);

  return (
    <AuthCard title="Email verification" footer={<Link href="/login">Go to sign in</Link>}>
      {status.kind === "pending" ? (
        <div className="row">
          <Spinner /> Verifying your email…
        </div>
      ) : null}
      {status.kind === "verified" ? (
        <Alert variant="success">Your email address has been verified.</Alert>
      ) : null}
      {status.kind === "failed" ? <Alert variant="error">{status.message}</Alert> : null}
    </AuthCard>
  );
}
