"use client";

import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { setUnauthorizedHandler } from "@/lib/api";
import { useAuthStore } from "@/store/auth-store";

import { Spinner } from "./spinner";

export function AuthGate({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const status = useAuthStore((state) => state.status);
  const loadUser = useAuthStore((state) => state.loadUser);
  const expireSession = useAuthStore((state) => state.expireSession);

  useEffect(() => {
    setUnauthorizedHandler(expireSession);
    return () => setUnauthorizedHandler(null);
  }, [expireSession]);

  useEffect(() => {
    if (status === "idle") void loadUser();
  }, [status, loadUser]);

  useEffect(() => {
    if (status === "unauthenticated") {
      router.replace(`/login?next=${encodeURIComponent(pathname)}`);
    }
  }, [status, pathname, router]);

  if (status === "authenticated") return <>{children}</>;

  if (status === "error") {
    return (
      <div className="center stack" style={{ justifyItems: "center" }}>
        <p>We couldn&apos;t load your session. Please check your connection.</p>
        <button type="button" className="button" onClick={() => void loadUser()}>
          Try again
        </button>
      </div>
    );
  }

  return (
    <div className="center">
      <Spinner large />
    </div>
  );
}
