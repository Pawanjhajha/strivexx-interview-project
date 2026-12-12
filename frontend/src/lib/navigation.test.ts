import { describe, expect, it } from "vitest";

import { safeRedirectTarget } from "./navigation";

describe("safeRedirectTarget", () => {
  it("keeps same-site relative paths", () => {
    expect(safeRedirectTarget("/profile?tab=1")).toBe("/profile?tab=1");
  });

  it.each(["https://evil.test", "//evil.test", "/\\evil.test", "javascript:alert(1)", "", null])(
    "falls back for unsafe target %s",
    (target) => {
      expect(safeRedirectTarget(target)).toBe("/dashboard");
    },
  );
});
