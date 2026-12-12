import { describe, expect, it } from "vitest";

import { loginSchema, registerSchema, resetPasswordSchema } from "./validation";

const validRegistration = {
  name: "Jane Doe",
  email: "jane@example.com",
  password: "Sup3rSecret!",
  confirmPassword: "Sup3rSecret!",
};

describe("registerSchema", () => {
  it("accepts valid input", () => {
    expect(registerSchema.safeParse(validRegistration).success).toBe(true);
  });

  it("rejects passwords without a digit", () => {
    const result = registerSchema.safeParse({
      ...validRegistration,
      password: "onlyletters",
      confirmPassword: "onlyletters",
    });
    expect(result.success).toBe(false);
  });

  it("reports mismatched confirmation on the confirmPassword field", () => {
    const result = registerSchema.safeParse({ ...validRegistration, confirmPassword: "different1" });
    expect(result.success).toBe(false);
    if (!result.success) expect(result.error.issues[0]?.path).toEqual(["confirmPassword"]);
  });
});

describe("loginSchema", () => {
  it("requires a well-formed email and a password", () => {
    expect(loginSchema.safeParse({ email: "nope", password: "x" }).success).toBe(false);
    expect(loginSchema.safeParse({ email: "a@b.co", password: "" }).success).toBe(false);
    expect(loginSchema.safeParse({ email: "a@b.co", password: "x" }).success).toBe(true);
  });
});

describe("resetPasswordSchema", () => {
  it("enforces the same strength rules as registration", () => {
    expect(resetPasswordSchema.safeParse({ password: "short1", confirmPassword: "short1" }).success).toBe(false);
  });
});
