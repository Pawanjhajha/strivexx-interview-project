import { API_PREFIX, BACKEND_URL } from "./config";

interface BackendRequestOptions {
  method?: string;
  body?: string;
  accessToken?: string;
  clientIp?: string;
}

export function backendRequest(
  path: string,
  { method = "GET", body, accessToken, clientIp }: BackendRequestOptions = {},
): Promise<Response> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`;
  if (clientIp) headers["X-Forwarded-For"] = clientIp;

  return fetch(`${BACKEND_URL}${API_PREFIX}${path}`, {
    method,
    headers,
    body,
    cache: "no-store",
    signal: AbortSignal.timeout(10_000),
  });
}

export function resolveClientIp(headers: Headers): string {
  const forwarded = headers.get("x-forwarded-for");
  const last = forwarded?.split(",").at(-1)?.trim();
  return last || headers.get("x-real-ip") || "unknown";
}

export function isSameOrigin(headers: Headers): boolean {
  const origin = headers.get("origin");
  if (!origin) return true;
  const host = headers.get("x-forwarded-host") ?? headers.get("host");
  try {
    return new URL(origin).host === host;
  } catch {
    return false;
  }
}
