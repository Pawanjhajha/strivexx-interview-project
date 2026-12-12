import { create } from "zustand";

import { authApi } from "@/lib/auth-api";
import { ApiError } from "@/lib/api";
import type { User } from "@/lib/types";

type AuthStatus = "idle" | "loading" | "authenticated" | "unauthenticated" | "error";

interface AuthState {
  user: User | null;
  status: AuthStatus;
  loadUser: () => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  expireSession: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  status: "idle",

  loadUser: async () => {
    set({ status: "loading" });
    try {
      set({ user: await authApi.me(), status: "authenticated" });
    } catch (error) {
      const unauthenticated = error instanceof ApiError && error.status === 401;
      set({ user: null, status: unauthenticated ? "unauthenticated" : "error" });
    }
  },

  login: async (email, password) => {
    const user = await authApi.login(email, password);
    set({ user, status: "authenticated" });
  },

  logout: async () => {
    try {
      await authApi.logout();
    } finally {
      set({ user: null, status: "unauthenticated" });
    }
  },

  expireSession: () => set({ user: null, status: "unauthenticated" }),
}));
