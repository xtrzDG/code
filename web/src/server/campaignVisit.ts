/**
 * Campaign visits of the public site, for the founder's outreach page
 * (/admin/outreach): when a page of the public site in a language ("/en",
 * "/ru/for/hotel") is opened by a link with a `ref` code or utm_* values,
 * the proxy reports the visit to the API (POST /v1/site/campaign-visits):
 * the page (path only), the link's values, the referring site (host only),
 * the country Cloudflare guessed (CF-IPCountry) and the browser
 * (User-Agent, 300 characters). No cookie is read or set and the address is
 * never sent in the body (the API limits visits per address from the
 * trusted X-Forwarded-For). A report waits at most 800 ms and never changes
 * the page: a failure is dropped.
 *
 * The same link values go with the visitor to the sign-in page
 * (`withLinkCampaign`), so a sign-up keeps its `ref` code without the
 * consented `aw_attr` cookie (server/attributionCookie.ts).
 */

import type { NextRequest } from "next/server";

import {
  campaignSearch,
  isPublicSitePage,
  linkAttribution,
  referrerHost,
  type SignupAttribution,
} from "@/lib/attribution";

import { buildUpstreamHeaders, callBackend, sanitizeRequestId } from "./backend";

export const CAMPAIGN_VISIT_PATH = "/v1/site/campaign-visits";
const CAMPAIGN_VISIT_TIMEOUT_MS = 800;
const MAX_USER_AGENT_LENGTH = 300;
const REDIRECT_MIN_STATUS = 300;
const COUNTRY = /^[A-Z]{2}$/;
/** Cloudflare's "unknown" and "Tor" values of CF-IPCountry. */
const NOT_A_COUNTRY = new Set(["XX", "T1"]);
const LANDING_PATH = /^\/[A-Za-z0-9_\-/.~%]{0,199}$/;

export interface CampaignVisit {
  path: string;
  referral_code?: string;
  utm_source?: string;
  utm_medium?: string;
  utm_campaign?: string;
  utm_term?: string;
  utm_content?: string;
  referrer_host?: string;
  country_code?: string;
  user_agent?: string;
}

/** Link values a visit counts by: a `ref` code or a utm_* campaign (a `src` tag alone does not). */
function campaignOf(attribution: SignupAttribution | null): Omit<CampaignVisit, "path"> | null {
  if (attribution === null) {
    return null;
  }
  const { source_tag: _sourceTag, ...campaign } = attribution;
  return Object.values(campaign).some((value) => value !== undefined) ? campaign : null;
}

/** A prefetch or a client-side navigation's data request: not a visit of its own. */
function isBackgroundRequest(headers: Headers): boolean {
  return (
    headers.has("rsc") ||
    headers.has("next-router-prefetch") ||
    /prefetch/i.test(headers.get("purpose") ?? "") ||
    /prefetch/i.test(headers.get("sec-purpose") ?? "")
  );
}

function countryOf(headers: Headers): string | undefined {
  const country = headers.get("cf-ipcountry")?.trim().toUpperCase() ?? "";
  return COUNTRY.test(country) && !NOT_A_COUNTRY.has(country) ? country : undefined;
}

function userAgentOf(headers: Headers): string | undefined {
  const printable = (headers.get("user-agent") ?? "").replace(/[^\x20-\x7e]/g, "").trim();
  return printable ? printable.slice(0, MAX_USER_AGENT_LENGTH).trim() : undefined;
}

/**
 * The visit to report for a page request, or null: only a GET of a public
 * page in a language that is answered (not redirected), opened by a
 * campaign link, and not a prefetch.
 */
export function campaignVisitOf(request: NextRequest, responseStatus: number): CampaignVisit | null {
  const { pathname, searchParams, hostname } = request.nextUrl;
  if (
    request.method !== "GET" ||
    responseStatus >= REDIRECT_MIN_STATUS ||
    !isPublicSitePage(pathname) ||
    !LANDING_PATH.test(pathname) ||
    isBackgroundRequest(request.headers)
  ) {
    return null;
  }
  const campaign = campaignOf(linkAttribution(searchParams));
  if (campaign === null) {
    return null;
  }
  const visit: CampaignVisit = { path: pathname, ...campaign };
  const referrer = referrerHost(request.headers.get("referer"), hostname);
  const country = countryOf(request.headers);
  const userAgent = userAgentOf(request.headers);
  return {
    ...visit,
    ...(referrer ? { referrer_host: referrer } : {}),
    ...(country ? { country_code: country } : {}),
    ...(userAgent ? { user_agent: userAgent } : {}),
  };
}

/** Send the visit to the API; whatever happens, the page goes on. */
export async function reportCampaignVisit(visit: CampaignVisit, incoming: Headers): Promise<void> {
  const headers = buildUpstreamHeaders(incoming, { requestId: sanitizeRequestId(null) });
  headers.set("content-type", "application/json");
  try {
    const response = await callBackend(CAMPAIGN_VISIT_PATH, {
      method: "POST",
      body: JSON.stringify(visit),
      headers,
      timeoutMs: CAMPAIGN_VISIT_TIMEOUT_MS,
    });
    await response.body?.cancel();
  } catch {
    // A visit that could not be counted is lost; the page never waits for it.
  }
}

/**
 * The campaign a visitor brings to the sign-in page: the link values of
 * the request itself (/create?ref=…), else of the public page they came
 * from (the Referer of a link on this site, which the site's
 * strict-origin-when-cross-origin policy sends whole between its own pages).
 */
export function navigationCampaign(request: NextRequest): URLSearchParams {
  const own = linkAttribution(request.nextUrl.searchParams);
  if (own !== null) {
    return campaignSearch(own);
  }
  const referer = request.headers.get("referer");
  if (!referer) {
    return new URLSearchParams();
  }
  try {
    const from = new URL(referer);
    const isOwnPublicPage = from.host === request.nextUrl.host && isPublicSitePage(from.pathname);
    return isOwnPublicPage ? campaignSearch(linkAttribution(from.searchParams)) : new URLSearchParams();
  } catch {
    return new URLSearchParams();
  }
}

/** `target` with the campaign's values added (those it has already stay). */
export function withLinkCampaign(target: URL, campaign: URLSearchParams): URL {
  for (const [name, value] of campaign) {
    if (!target.searchParams.has(name)) {
      target.searchParams.set(name, value);
    }
  }
  return target;
}
