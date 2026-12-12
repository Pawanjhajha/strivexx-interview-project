import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError, apiRequest, describeError, setUnauthorizedHandler } from "./api";

function mockFetch(response: Response) {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response));
}

afterEach(() => {
  vi.unstubAllGlobals();
  setUnauthorizedHandler(null);
});

describe("apiRequest", () => {
  it("maps the backend error envelope to ApiError", async () => {
    mockFetch(
      Response.json(
        { error: { code: "invalid_credentials", message: "Invalid email or password." } },
        { status: 401 },
      ),
    );

    await expect(apiRequest("/auth/login")).rejects.toMatchObject({
      status: 401,
      code: "invalid_credentials",
      message: "Invalid email or password.",
    });
  });

  it("notifies the unauthorized handler on an expired session but not on bad credentials", async () => {
    const handler = vi.fn();
    setUnauthorizedHandler(handler);

    mockFetch(Response.json({ error: { code: "invalid_credentials", message: "x" } }, { status: 401 }));
    await apiRequest("/auth/login").catch(() => undefined);
    expect(handler).not.toHaveBeenCalled();

    mockFetch(Response.json({ error: { code: "unauthorized", message: "x" } }, { status: 401 }));
    await apiRequest("/users/me").catch(() => undefined);
    expect(handler).toHaveBeenCalledOnce();
  });

  it("returns a friendly error when the network is down", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("fetch failed")));

    await expect(apiRequest("/users/me")).rejects.toMatchObject({ code: "network_error" });
  });
});

describe("describeError", () => {
  it("includes the retry window for throttled logins", () => {
    const error = new ApiError(429, "too_many_attempts", "Too many", [], 600);
    expect(describeError(error)).toBe("Too many failed attempts. Try again in 10 minutes.");
  });

  it("surfaces the first field-level validation message", () => {
    const error = new ApiError(422, "validation_error", "Invalid", [
      { field: "password", message: "too short" },
    ]);
    expect(describeError(error)).toBe("password: too short");
  });

  it("hides unknown error internals", () => {
    expect(describeError(new Error("boom"))).toBe("Something went wrong. Please try again.");
  });
});
