export interface ProxyRoute {
  methods: readonly string[];
  authenticated: boolean;
}

export const PROXY_ROUTES: Readonly<Record<string, ProxyRoute>> = {
  "auth/register": { methods: ["POST"], authenticated: false },
  "auth/verify-email": { methods: ["POST"], authenticated: false },
  "auth/forgot-password": { methods: ["POST"], authenticated: false },
  "auth/reset-password": { methods: ["POST"], authenticated: false },
  "auth/resend-verification": { methods: ["POST"], authenticated: true },
  "users/me": { methods: ["GET"], authenticated: true },
  users: { methods: ["GET"], authenticated: true },
  dashboard: { methods: ["GET"], authenticated: true },
};
