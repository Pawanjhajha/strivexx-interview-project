import { type NextRequest, NextResponse } from "next/server";

import { backendRequest, isSameOrigin, resolveClientIp } from "@/lib/server/backend";
import { REFRESH_COOKIE } from "@/lib/server/config";
import { clearSessionCookies } from "@/lib/server/session";

export async function POST(request: NextRequest): Promise<NextResponse> {
  if (!isSameOrigin(request.headers)) {
    return NextResponse.json(
      { error: { code: "forbidden", message: "Cross-origin requests are not allowed." } },
      { status: 403 },
    );
  }

  const refreshToken = request.cookies.get(REFRESH_COOKIE)?.value;
  if (refreshToken) {
    await backendRequest("/auth/logout", {
      method: "POST",
      body: JSON.stringify({ refresh_token: refreshToken }),
      clientIp: resolveClientIp(request.headers),
    }).catch(() => undefined);
  }

  const response = new NextResponse(null, { status: 204 });
  clearSessionCookies(response);
  return response;
}
