import { type NextRequest, NextResponse } from "next/server";

import { backendRequest, isSameOrigin, resolveClientIp } from "@/lib/server/backend";
import { ACCESS_COOKIE, REFRESH_COOKIE } from "@/lib/server/config";
import { PROXY_ROUTES } from "@/lib/server/routes";
import { clearSessionCookies, refreshSession, setSessionCookies } from "@/lib/server/session";
import type { TokenPair } from "@/lib/types";

type RouteContext = { params: Promise<{ path: string[] }> };

function errorResponse(status: number, code: string, message: string): NextResponse {
  return NextResponse.json({ error: { code, message } }, { status });
}

async function proxy(request: NextRequest, { params }: RouteContext): Promise<NextResponse> {
  const { path } = await params;
  const route = PROXY_ROUTES[path.join("/")];

  if (!route) return errorResponse(404, "not_found", "Not Found");
  if (!route.methods.includes(request.method)) {
    return errorResponse(405, "method_not_allowed", "Method Not Allowed");
  }
  if (request.method !== "GET" && !isSameOrigin(request.headers)) {
    return errorResponse(403, "forbidden", "Cross-origin requests are not allowed.");
  }

  const clientIp = resolveClientIp(request.headers);
  const body = request.method === "GET" ? undefined : await request.text();
  const target = `/${path.join("/")}${request.nextUrl.search}`;
  const call = (accessToken?: string) =>
    backendRequest(target, { method: request.method, body, accessToken, clientIp });

  const accessToken = request.cookies.get(ACCESS_COOKIE)?.value;
  const refreshToken = request.cookies.get(REFRESH_COOKIE)?.value;

  let upstream: Response;
  let rotated: TokenPair | null = null;
  let sessionExpired = false;

  try {
    upstream = route.authenticated && accessToken ? await call(accessToken) : await call();

    if (route.authenticated && upstream.status === 401) {
      if (refreshToken) {
        rotated = await refreshSession(refreshToken, clientIp);
        if (rotated) upstream = await call(rotated.access_token);
      }
      sessionExpired = upstream.status === 401;
    }
  } catch {
    return errorResponse(502, "upstream_unavailable", "The service is temporarily unavailable.");
  }

  const payload = upstream.status === 204 ? null : await upstream.text();
  const response = new NextResponse(payload, {
    status: upstream.status,
    headers: { "Content-Type": upstream.headers.get("Content-Type") ?? "application/json" },
  });

  if (sessionExpired) clearSessionCookies(response);
  else if (rotated) setSessionCookies(response, rotated);

  return response;
}

export const GET = proxy;
export const POST = proxy;
