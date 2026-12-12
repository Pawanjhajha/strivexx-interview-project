"use client";

import { useEffect, useState } from "react";

import { Alert } from "@/components/alert";
import { Spinner } from "@/components/spinner";
import { ApiError, describeError } from "@/lib/api";
import { authApi } from "@/lib/auth-api";
import { formatDate } from "@/lib/format";
import type { UserPage } from "@/lib/types";
import { useAuthStore } from "@/store/auth-store";

const PAGE_SIZE = 10;

type State =
  | { kind: "loading" }
  | { kind: "ready"; page: UserPage }
  | { kind: "forbidden" }
  | { kind: "failed"; message: string };

export default function AdminUsersPage() {
  const role = useAuthStore((state) => state.user?.role);
  const [offset, setOffset] = useState(0);
  const [state, setState] = useState<State>({ kind: "loading" });

  useEffect(() => {
    if (role !== "admin") return;
    let cancelled = false;
    authApi
      .listUsers(PAGE_SIZE, offset)
      .then((page) => !cancelled && setState({ kind: "ready", page }))
      .catch((error: unknown) => {
        if (cancelled) return;
        const forbidden = error instanceof ApiError && error.status === 403;
        setState(forbidden ? { kind: "forbidden" } : { kind: "failed", message: describeError(error) });
      });
    return () => {
      cancelled = true;
    };
  }, [role, offset]);

  if (role !== "admin" || state.kind === "forbidden") {
    return <Alert variant="error">You do not have permission to view this page.</Alert>;
  }
  if (state.kind === "loading") {
    return (
      <div className="center">
        <Spinner large />
      </div>
    );
  }
  if (state.kind === "failed") return <Alert variant="error">{state.message}</Alert>;

  const { items, total } = state.page;
  const lastShown = Math.min(offset + PAGE_SIZE, total);

  return (
    <section className="card wide">
      <h1>Users</h1>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Status</th>
              <th>Joined</th>
            </tr>
          </thead>
          <tbody>
            {items.map((user) => (
              <tr key={user.id}>
                <td>{user.name}</td>
                <td>{user.email}</td>
                <td>
                  <span className="badge">{user.role}</span>
                </td>
                <td>
                  <span className={user.email_verified ? "badge ok" : "badge warn"}>
                    {user.email_verified ? "Verified" : "Unverified"}
                  </span>
                </td>
                <td>{formatDate(user.created_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="pagination">
        <span className="muted">
          {total === 0 ? "No users" : `${offset + 1}–${lastShown} of ${total}`}
        </span>
        <div className="row">
          <button
            type="button"
            className="button secondary"
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
          >
            Previous
          </button>
          <button
            type="button"
            className="button secondary"
            disabled={offset + PAGE_SIZE >= total}
            onClick={() => setOffset(offset + PAGE_SIZE)}
          >
            Next
          </button>
        </div>
      </div>
    </section>
  );
}
