import { NextResponse } from "next/server";

import type { TokenPair } from "../types";
import { backendRequest } from "./backend";
import {
  ACCESS_COOKIE,
  COOKIE_SECURE,
  REFRESH_COOKIE,
  REFRESH_COOKIE_MAX_AGE_SECONDS,
} from "./config";

const cookieBase = {
  httpOnly: true,
  secure: COOKIE_SECURE,
  sameSite: "lax" as const,
  path: "/",
};

export function setSessionCookies(response: NextResponse, tokens: TokenPair): void {
  response.cookies.set(ACCESS_COOKIE, tokens.access_token, {
    ...cookieBase,
    maxAge: tokens.expires_in,
  });
  response.cookies.set(REFRESH_COOKIE, tokens.refresh_token, {
    ...cookieBase,
    maxAge: REFRESH_COOKIE_MAX_AGE_SECONDS,
  });
}

export function clearSessionCookies(response: NextResponse): void {
  response.cookies.set(ACCESS_COOKIE, "", { ...cookieBase, maxAge: 0 });
  response.cookies.set(REFRESH_COOKIE, "", { ...cookieBase, maxAge: 0 });
}

const REFRESH_REUSE_WINDOW_MS = 10_000;
const inFlightRefreshes = new Map<string, Promise<TokenPair | null>>();

export function refreshSession(refreshToken: string, clientIp: string): Promise<TokenPair | null> {
  const existing = inFlightRefreshes.get(refreshToken);
  if (existing) return existing;

  const refresh = performRefresh(refreshToken, clientIp).finally(() => {
    setTimeout(() => inFlightRefreshes.delete(refreshToken), REFRESH_REUSE_WINDOW_MS).unref?.();
  });
  inFlightRefreshes.set(refreshToken, refresh);
  return refresh;
}

async function performRefresh(refreshToken: string, clientIp: string): Promise<TokenPair | null> {
  try {
    const response = await backendRequest("/auth/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token: refreshToken }),
      clientIp,
    });
    return response.ok ? ((await response.json()) as TokenPair) : null;
  } catch {
    return null;
  }
}
