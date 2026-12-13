/**
 * Helpers of the public landing page: which country's prices to show and
 * the trial every plan shares. Prices themselves: ./publicSite/prices.ts.
 */

import type { Schema } from "@/api/types";


export type PlanQuote = Schema<"PlanQuote">;

/** The language tags of an Accept-Language header, best first ("ru-RU,ka;q=0.8" -> ["ru-RU", "ka"]). */
export function acceptLanguageTags(header: string | null | undefined): string[] {
  if (!header) {
    return [];
  }
  return header
    .split(",")
    .map((part, index) => {
      const [tag = "", ...parameters] = part.trim().split(";");
      const q = parameters.map((parameter) => parameter.trim()).find((parameter) => parameter.startsWith("q="));
      const quality = q ? Number(q.slice(2)) : 1;
      return { tag: tag.trim(), quality: Number.isFinite(quality) ? quality : 0, index };
    })
    .filter((entry) => entry.tag !== "" && entry.tag !== "*" && entry.quality > 0)
    .sort((left, right) => right.quality - left.quality || left.index - right.index)
    .map((entry) => entry.tag);
}

/**
 * The country whose prices the public site shows: the one the visitor picked
 * (`?country=`), otherwise the United States. The site is international and
 * never guesses a country from the visitor's address or browser language, so
 * every visitor sees the same launch prices in US dollars unless they choose
 * another country.
 */
export const DEFAULT_LANDING_COUNTRY = "US";

export function pickLandingCountry(options: { requested?: string | null; available: readonly string[] }): string | null {
  const available = new Set(options.available.map((code) => code.toUpperCase()));
  const requested = options.requested?.trim().toUpperCase();
  if (requested && available.has(requested)) {
    return requested;
  }
  return available.has(DEFAULT_LANDING_COUNTRY) ? DEFAULT_LANDING_COUNTRY : null;
}

/** The free trial every plan shares ("14 days free on every plan"), or null when they differ or have none. */
export function sharedTrialDays(quotes: readonly PlanQuote[]): number | null {
  const days = new Set(quotes.map((quote) => quote.trial_days));
  const [only] = [...days];
  return days.size === 1 && only !== undefined && only > 0 ? only : null;
}
