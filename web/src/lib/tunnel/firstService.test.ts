import { afterEach, expect, it, vi } from "vitest";

import { firstPrice, readFirstService, rememberFirstService, suggestedName, type FirstService } from "./firstService";
import { saveFirstService } from "@/components/setup/firstAnswer/saveFirstService";

const { post, patch } = vi.hoisted(() => ({ post: vi.fn(), patch: vi.fn() }));
vi.mock("@/api/client", () => ({ api: { POST: post, PATCH: patch } }));

const draft: FirstService = {
  action: "96ec5c5d-ae60-46cf-b42c-a31087b7e444",
  title: "Lemon soup", price: "12,50", country: "IT", niche: "restaurant", kind: "menu_item", currency: "EUR",
  creation: { name: "Green Olive", timezone: "Europe/Rome", languages: ["it"], default_language: "it" },
};

afterEach(() => {
  vi.resetAllMocks();
  vi.unstubAllGlobals();
});

it("suggests a domain's business name and uses a temporary name for a phone or personal mailbox", () => {
  for (const email of [null, "someone@gmail.com", "someone@yahoo.co.uk", "person@localhost"]) {
    expect(suggestedName(email, "My business")).toBe("My business");
  }
  expect(suggestedName("owner@green-olive.example", "")).toBe("Green Olive");
  expect(suggestedName("book@eng.green-olive.co.uk", "")).toBe("Green Olive");
});

it("keeps zero and local decimals in currency minor units while refusing ambiguous or excessive precision", () => {
  expect(firstPrice("0", "USD")).toBe(0);
  expect(firstPrice("12,50", "EUR")).toBe(1250);
  expect(firstPrice("250", "JPY")).toBe(250);
  expect(firstPrice("1.255", "KWD")).toBe(1255);
  for (const text of ["", "-1", "1,200", "0.505", "99999999999999999", "later"]) {
    expect(firstPrice(text, "USD")).toBeNull();
  }
});

it("resumes an unfinished action only for its owner, and a finished one only at its own URL", () => {
  const entries = new Map<string, string>();
  vi.stubGlobal("sessionStorage", {
    setItem: (k: string, v: string) => entries.set(k, v),
    getItem: (k: string) => entries.get(k) ?? null,
    removeItem: (k: string) => entries.delete(k),
  });
  rememberFirstService("owner", draft);
  expect(readFirstService("owner", null)).toEqual(draft);
  expect(readFirstService("other", draft.action)).toBeNull();
  expect(readFirstService("owner", "different")).toBeNull();
  rememberFirstService("owner", { ...draft, reply: "12,50 €" });
  expect(readFirstService("owner", null)).toBeNull();
  expect(readFirstService("owner", draft.action)?.reply).toBe("12,50 €");
  rememberFirstService("owner", null);
  expect(readFirstService("owner", draft.action)).toBeNull();
  entries.set("aw-first-service:owner", "bad JSON");
  expect(readFirstService("owner", null)).toBeNull();
});

function result(data: unknown) {
  return { data, response: new Response(null, { status: 200 }) };
}

it("retries only missing writes and displays the assistant's actual answer", async () => {
  const question = 'How much is "Lemon soup"?';
  let checkpoint = draft;
  const keep = (next: FirstService) => { checkpoint = next; };
  patch.mockResolvedValue(result({}));
  post.mockResolvedValueOnce(result({ business: { id: "business" } }))
    .mockResolvedValueOnce(result({ id: "soup" }))
    .mockRejectedValueOnce(new Error("test reply lost"));
  await expect(saveFirstService(draft, keep, question)).rejects.toThrow();
  expect(checkpoint).toMatchObject({ businessId: "business", itemId: "soup" });
  expect(post.mock.calls[0]?.[1].headers["Idempotency-Key"]).toBe(draft.action);
  expect(post.mock.calls[1]?.[1]).toMatchObject({
    headers: { "Idempotency-Key": draft.action + "-offer" },
    body: { title: "Lemon soup", kind: "menu_item", price_minor: 1250 },
  });
  post.mockClear().mockResolvedValueOnce(result({ text: null }));
  expect(await saveFirstService(checkpoint, keep, question)).toBeNull();
  expect(checkpoint.reply).toBeUndefined();
  const nextAttempt = checkpoint.chatAttempt;
  expect(nextAttempt).toBeTruthy();
  post.mockResolvedValueOnce(result({ text: "La zuppa costa 12,50 €." }));
  expect(await saveFirstService(checkpoint, keep, question)).toBe("La zuppa costa 12,50 €.");
  expect(checkpoint.reply).toBe("La zuppa costa 12,50 €.");
  expect(post.mock.calls.map((call) => call[1].headers["Idempotency-Key"])).toEqual([draft.action + "-chat", nextAttempt]);
  for (const [index, call] of post.mock.calls.entries()) {
    expect(call).toMatchObject(["/v1/businesses/{business_id}/test-chat", {
      params: { path: { business_id: "business" } }, body: { text: question, session_key: index === 0 ? draft.action : nextAttempt },
    }]);
  }
});

it("keeps the saved service and retries outside a handed-off test conversation", async () => {
  let saved: FirstService = { ...draft, businessId: "business", itemId: "soup" };
  const remember = (next: FirstService) => { saved = next; };
  post.mockClear().mockResolvedValueOnce(result({ text: "I'll find a colleague.", is_handed_off: true }));
  expect(await saveFirstService(saved, remember, "Price?")).toBeNull();
  expect(saved.reply).toBeUndefined();
  const retry = saved.chatAttempt;
  expect(retry).toBeTruthy();
  expect(retry).not.toBe(draft.action);
  post.mockResolvedValueOnce(result({ text: "12,50 €", is_handed_off: false }));
  expect(await saveFirstService(saved, remember, "Price?")).toBe("12,50 €");
  expect(post.mock.calls.map(([, options]) => options.body.session_key)).toEqual([draft.action, retry]);
  expect(saved.itemId).toBe("soup");
});
