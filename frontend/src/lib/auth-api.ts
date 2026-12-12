import { apiRequest } from "./api";
import type { Dashboard, User, UserPage } from "./types";

interface Message {
  message: string;
}

export const authApi = {
  login: (email: string, password: string) =>
    apiRequest<User>("/auth/login", { method: "POST", body: { email, password } }),
  logout: () => apiRequest<void>("/auth/logout", { method: "POST" }),
  register: (name: string, email: string, password: string) =>
    apiRequest<User>("/auth/register", { method: "POST", body: { name, email, password } }),
  verifyEmail: (token: string) =>
    apiRequest<Message>("/auth/verify-email", { method: "POST", body: { token } }),
  resendVerification: () =>
    apiRequest<Message>("/auth/resend-verification", { method: "POST" }),
  forgotPassword: (email: string) =>
    apiRequest<Message>("/auth/forgot-password", { method: "POST", body: { email } }),
  resetPassword: (token: string, password: string) =>
    apiRequest<Message>("/auth/reset-password", { method: "POST", body: { token, password } }),
  me: () => apiRequest<User>("/users/me"),
  dashboard: () => apiRequest<Dashboard>("/dashboard"),
  listUsers: (limit: number, offset: number) =>
    apiRequest<UserPage>(`/users?limit=${limit}&offset=${offset}`),
};
