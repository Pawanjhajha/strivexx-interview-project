import { type NextRequest, NextResponse } from "next/server";

import { backendRequest, isSameOrigin, resolveClientIp } from "@/lib/server/backend";
import { setSessionCookies } from "@/lib/server/session";
import type { TokenPair } from "@/lib/types";

export async function POST(request: NextRequest): Promise<NextResponse> {
  if (!isSameOrigin(request.headers)) {
    return NextResponse.json(
      { error: { code: "forbidden", message: "Cross-origin requests are not allowed." } },
      { status: 403 },
    );
  }

  const clientIp = resolveClientIp(request.headers);

  try {
    const login = await backendRequest("/auth/login", {
      method: "POST",
      body: await request.text(),
      clientIp,
    });

    if (!login.ok) {
      const headers = new Headers({ "Content-Type": "application/json" });
      const retryAfter = login.headers.get("Retry-After");
      if (retryAfter) headers.set("Retry-After", retryAfter);
      return new NextResponse(await login.text(), { status: login.status, headers });
    }

    const tokens = (await login.json()) as TokenPair;
    const profile = await backendRequest("/users/me", { accessToken: tokens.access_token });
    const response = new NextResponse(await profile.text(), {
      status: profile.status,
      headers: { "Content-Type": "application/json" },
    });
    if (profile.ok) setSessionCookies(response, tokens);
    return response;
  } catch {
    return NextResponse.json(
      {
        error: {
          code: "upstream_unavailable",
          message: "The service is temporarily unavailable.",
        },
      },
      { status: 502 },
    );
  }
}
