import type { ApiErrorBody, ApiErrorDetail } from "./types";

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly details: ApiErrorDetail[] = [],
    readonly retryAfterSeconds: number | null = null,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

type UnauthorizedHandler = () => void;
let onUnauthorized: UnauthorizedHandler | null = null;

export function setUnauthorizedHandler(handler: UnauthorizedHandler | null): void {
  onUnauthorized = handler;
}

interface RequestOptions {
  method?: "GET" | "POST";
  body?: unknown;
}

const NETWORK_ERROR_MESSAGE = "Unable to reach the server. Check your connection and try again.";

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = "GET", body } = options;

  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers: body === undefined ? undefined : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      credentials: "same-origin",
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, "network_error", NETWORK_ERROR_MESSAGE);
  }

  if (response.ok) {
    return (response.status === 204 ? undefined : await response.json()) as T;
  }

  const error = await toApiError(response);
  if (error.status === 401 && error.code !== "invalid_credentials") onUnauthorized?.();
  throw error;
}

async function toApiError(response: Response): Promise<ApiError> {
  const retryAfter = Number(response.headers.get("Retry-After"));
  const retryAfterSeconds = Number.isFinite(retryAfter) && retryAfter > 0 ? retryAfter : null;

  try {
    const { error } = (await response.json()) as ApiErrorBody;
    return new ApiError(
      response.status,
      error.code,
      error.message,
      error.details,
      retryAfterSeconds,
    );
  } catch {
    return new ApiError(
      response.status,
      "unknown_error",
      "Something went wrong. Please try again.",
      [],
      retryAfterSeconds,
    );
  }
}

export function describeError(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.code === "too_many_attempts" && error.retryAfterSeconds) {
      const minutes = Math.ceil(error.retryAfterSeconds / 60);
      return `Too many failed attempts. Try again in ${minutes} minute${minutes === 1 ? "" : "s"}.`;
    }
    const first = error.details[0];
    return first?.field ? `${first.field}: ${first.message}` : error.message;
  }
  return "Something went wrong. Please try again.";
}
