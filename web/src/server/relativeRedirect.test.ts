import { describe, expect, it } from "vitest";

import { redirectTo, relativeLocation } from "./relativeRedirect";

describe("relativeRedirect", () => {
  it("keeps the path, query and hash and drops the server's own address", () => {
    const internal = new URL("https://0.0.0.0:10000/login?next=%2Fadmin&reason=expired#top");

    expect(relativeLocation(internal)).toBe("/login?next=%2Fadmin&reason=expired#top");
    expect(relativeLocation("/login?next=%2Fadmin")).toBe("/login?next=%2Fadmin");
  });

  it("answers a temporary redirect by default and the status it is given otherwise", () => {
    const response = redirectTo(new URL("http://localhost:10000/b?x=1"));

    expect(response.status).toBe(307);
    expect(response.headers.get("location")).toBe("/b?x=1");
    expect(redirectTo("/c/new", 308).status).toBe(308);
  });

  it("never lets another host or a scheme-relative path through", () => {
    expect(relativeLocation("//evil.example/x")).toBe("/x");
    expect(relativeLocation("https://evil.example/x?y=1")).toBe("/x?y=1");
  });
});
