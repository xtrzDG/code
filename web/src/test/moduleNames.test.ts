import { readdirSync } from "node:fs";
import path from "node:path";

import { expect, it } from "vitest";

it("resolves TypeScript modules unambiguously on case-insensitive filesystems", () => {
  const files = readdirSync(path.resolve(__dirname, ".."), { recursive: true, encoding: "utf8" });
  const modules = new Map<string, string>();
  for (const file of files.filter((name) => /\.tsx?$/.test(name))) {
    const key = file.replace(/\.tsx?$/, "").toLowerCase();
    expect(modules.get(key), `Ambiguous import for ${file}`).toBeUndefined();
    modules.set(key, file);
  }
});
