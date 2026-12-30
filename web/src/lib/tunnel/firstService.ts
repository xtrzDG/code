import type { NicheKey, RequestBody } from "@/api/types";
import { majorToMinor, moneyInputProblem, parseDecimalInput } from "@/lib/format";
import { z } from "@/lib/zod";

const personalDomains = new Set(["gmail", "googlemail", "yahoo", "hotmail", "outlook", "live", "icloud", "me", "aol", "proton", "protonmail", "mail", "yandex", "gmx"]);

/** A suggested name, editable in the business profile. Never use the mailbox itself. */
export function suggestedName(email: string | null | undefined, fallback: string): string {
  const domain = email?.split("@")[1]?.toLowerCase();
  if (!domain) return fallback;
  const labels = domain.split(".");
  const secondLevel = labels.at(-2);
  const commonSecondLevel = ["co", "com", "org", "net"].includes(secondLevel ?? "");
  const company = commonSecondLevel && labels.at(-1)?.length === 2 ? labels.at(-3) : secondLevel;
  if (!company || company.startsWith("xn--") || personalDomains.has(company)) return fallback;
  const words = company.split("-").filter(Boolean);
  const name = words.map((word) => word[0]!.toUpperCase() + word.slice(1)).join(" ");
  return name.length >= 2 ? name : fallback;
}

export function firstPrice(input: string, currency: string): number | null {
  if (!input.trim() || moneyInputProblem(input, currency)) return null;
  const value = parseDecimalInput(input, currency);
  if (value === null || !Number.isFinite(value) || value < 0) return null;
  const minor = majorToMinor(value, currency);
  return Number.isSafeInteger(minor) ? minor : null;
}

const checkpoint = z.object({
  action: z.string().uuid(),
  title: z.string(),
  price: z.string(),
  country: z.string(),
  niche: z.string(),
  kind: z.enum(["menu_item", "service", "room_type", "package", "vehicle", "product", "faq", "policy"]),
  currency: z.string(),
  creation: z.object({ name: z.string(), timezone: z.string(), languages: z.array(z.string()), default_language: z.string() }),
  businessId: z.string().optional(),
  itemId: z.string().optional(),
  chatAttempt: z.string().optional(),
  callRequested: z.boolean().optional(),
  reply: z.string().optional(),
});
export type FirstService = z.infer<typeof checkpoint>;

export function readFirstService(user: string, action: string | null): FirstService | null {
  try {
    const value = checkpoint.safeParse(JSON.parse(sessionStorage.getItem("aw-first-service:" + user) ?? "null"));
    return value.success && (action === value.data.action || (!action && !value.data.reply)) ? value.data : null;
  } catch {
    return null;
  }
}

export function rememberFirstService(user: string, value: FirstService | null): void {
  try {
    if (value) sessionStorage.setItem("aw-first-service:" + user, JSON.stringify(value));
    else sessionStorage.removeItem("aw-first-service:" + user);
  } catch {
    // The in-memory checkpoint still protects the current page's retry.
  }
}

export function creationBody(draft: FirstService): RequestBody<"/v1/assistants", "post"> {
  return { ...draft.creation, niche_key: draft.niche as NicheKey, country_code: draft.country };
}
