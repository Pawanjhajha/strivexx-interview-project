"use client";

import { formatDate } from "@/lib/format";
import { useAuthStore } from "@/store/auth-store";

export default function ProfilePage() {
  const user = useAuthStore((state) => state.user);
  if (!user) return null;

  return (
    <section className="card wide stack">
      <h1>Your profile</h1>
      <dl className="definition">
        <dt>Name</dt>
        <dd>{user.name}</dd>
        <dt>Email</dt>
        <dd>{user.email}</dd>
        <dt>Member since</dt>
        <dd>{formatDate(user.created_at)}</dd>
        <dt>Role</dt>
        <dd>
          <span className="badge">{user.role}</span>
        </dd>
        <dt>Email status</dt>
        <dd>
          <span className={user.email_verified ? "badge ok" : "badge warn"}>
            {user.email_verified ? "Verified" : "Unverified"}
          </span>
        </dd>
      </dl>
    </section>
  );
}
