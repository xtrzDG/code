/**
 * Runs before every page (not /api, not static files):
 *  - a plain form POST (the payment page's return) becomes a GET (303);
 *  - visitors without a session go to /login?next=<page>;
 *  - signed-in users opening /login go to their businesses;
 *  - Server Components learn the current path (for "back after sign-in");
 *  - a signed-in user without a language cookie gets the account language;
 *  - every page gets a Content Security Policy with a fresh nonce, which
 *    Next.js puts on its own scripts, and the endpoint its violations are
 *    reported to (server/contentSecurityPolicy.ts); the pages where an
 *    owner signs in with Facebook also let its SDK in
 *    (lib/metaSignInPages.ts), and the pages that send a payer to a payment
 *    page allow no third-party host at all (lib/paymentPages.ts);
 *  - the header of the old middleware bypass (`x-middleware-subrequest`,
 *    CVE-2025-29927) is dropped from every request passed on
 *    (server/middlewareSubrequest.ts);
 *  - a session under the cookie's old name moves to `__Host-aw_session`
 *    outside production; in production that cookie is only dropped
 *    (server/sessionCookie.ts);
 *  - the public hosted chat page (/c/{address}) gets its business and a
 *    stricter policy (server/hostedChatProxy.ts); no /c/ page is indexed;
 *  - a guest's booking page (/r/{token}) is never indexed, cached or
 *    named in a Referer (the address is the key to the booking);
 *  - a visitor's first landing or hosted chat page keeps where they came
 *    from in the `aw_attr` cookie, only once they accepted it on the
 *    public site's cookie banner (`aw_consent`); without consent the
 *    cookie is never set and one already there is dropped
 *    (server/attributionCookie.ts);
 *  - a public page in a language opened by a campaign link (`ref`, utm_*)
 *    is reported to the founder's outreach page without a cookie, and the
 *    link's values go with the visitor to the sign-in page, so the sign-up
 *    keeps its `ref` code without the cookie too (server/campaignVisit.ts);
 *  - a public page in a language (/ka, /ru/for/hotel) is rendered in it,
 *    and a first-time visitor's cabinet starts in it too; a legal page
 *    without a language (/privacy) goes to the reader's (lib/publicSite).
 */

import { NextResponse, type NextFetchEvent, type NextRequest } from "next/server";

import { LOCALE_COOKIE, matchLocale, negotiateLocale, resolveLocale, DEFAULT_LOCALE } from "@/i18n/config";
import { isMetaSignInPage } from "@/lib/metaSignInPages";
import { isPaymentPage } from "@/lib/paymentPages";
import { HOME_PATH, LOGIN_PATH, isProtectedPath, loginPath, safeNextPath } from "@/lib/navigation";
import { PATH_LOCALE_HEADER, localizedRedirectPath, pathLocale } from "@/lib/publicSite/paths";
import { isBookingPagePath } from "@/lib/bookingPage/paths";
import { PATHNAME_HEADER, buildUpstreamHeaders, callBackend, sanitizeRequestId } from "@/server/backend";
import { rememberFirstVisit } from "@/server/attributionCookie";
import { campaignVisitOf, navigationCampaign, reportCampaignVisit, withLinkCampaign } from "@/server/campaignVisit";
import { isCookieSecure, localeCookieOptions } from "@/server/cookieSecurity";
import {
  NONCE_HEADER,
  REPORTING_ENDPOINTS,
  REPORTING_ENDPOINTS_HEADER,
  buildContentSecurityPolicy,
  createNonce,
} from "@/server/contentSecurityPolicy";
import { HOSTED_CHAT_HEADER, hostedChatAddress, isHostedChatPath } from "@/server/hostedChat";
import { NOINDEX, ROBOTS_HEADER, routeHostedChat } from "@/server/hostedChatProxy";
import { forwardedRequestHeaders } from "@/server/middlewareSubrequest";
import { migrateLegacySessionCookie, readSessionToken } from "@/server/sessionCookie";

const CSP_HEADER = "content-security-policy";

const LOCALE_LOOKUP_TIMEOUT_MS = 3_000;

async function accountLocale(token: string): Promise<string | null> {
  try {
    const response = await callBackend("/v1/me", {
      headers: buildUpstreamHeaders(null, { token, requestId: sanitizeRequestId(null) }),
      timeoutMs: LOCALE_LOOKUP_TIMEOUT_MS,
    });
    if (!response.ok) {
      return null;
    }
    const me = (await response.json()) as { user?: { locale?: string } };
    return me.user?.locale ?? null;
  } catch {
    return null;
  }
}

export async function proxy(request: NextRequest, event?: NextFetchEvent): Promise<NextResponse> {
  const response = await route(request);
  migrateLegacySessionCookie(request, response);
  rememberFirstVisit(request, response);
  const visit = campaignVisitOf(request, response.status);
  if (visit) {
    // Sent beside the page, never before it (at most 800 ms, failures dropped).
    const report = reportCampaignVisit(visit, request.headers);
    event?.waitUntil(report);
  }
  return response;
}

async function route(request: NextRequest): Promise<NextResponse> {
  const { pathname, search, searchParams } = request.nextUrl;
  const token = readSessionToken(request.cookies, request.headers);

  // The payment page (Flitt) returns the payer with a cross-site form POST,
  // which never carries the SameSite=Lax session cookie. Pages take no plain
  // POSTs (Server Actions send Next-Action), so answer 303: the browser
  // repeats the visit as a GET, which does carry the cookie.
  if (request.method === "POST" && !request.headers.has("next-action")) {
    return NextResponse.redirect(new URL(`${pathname}${search}`, request.url), 303);
  }

  const hostedChat = hostedChatAddress(pathname);
  if (hostedChat !== null) {
    return routeHostedChat(request, hostedChat);
  }

  if (!token && isProtectedPath(pathname)) {
    const login = new URL(loginPath({ next: `${pathname}${search}` }), request.url);
    return NextResponse.redirect(withLinkCampaign(login, navigationCampaign(request)));
  }
  if (!token && pathname === LOGIN_PATH && request.method === "GET") {
    // "Sign in" on a page opened by a campaign link: the link's values come along.
    const campaign = navigationCampaign(request);
    if ([...campaign.keys()].some((name) => !searchParams.has(name))) {
      return NextResponse.redirect(withLinkCampaign(new URL(request.url), campaign));
    }
  }
  if (token && pathname === LOGIN_PATH && !searchParams.has("reason")) {
    return NextResponse.redirect(new URL(safeNextPath(searchParams.get("next"), HOME_PATH), request.url));
  }
  const readerLocale = resolveLocale({
    cookieValue: request.cookies.get(LOCALE_COOKIE)?.value,
    acceptLanguage: request.headers.get("accept-language"),
  });
  const localized = localizedRedirectPath(pathname, readerLocale);
  if (localized !== null) {
    return NextResponse.redirect(new URL(`${localized}${search}`, request.url));
  }

  const requestHeaders = forwardedRequestHeaders(request);
  requestHeaders.set(PATHNAME_HEADER, `${pathname}${search}`);
  // Next.js reads the nonce from the request's policy while rendering.
  const nonce = createNonce();
  const policy = buildContentSecurityPolicy({
    nonce,
    isDevelopment: process.env.NODE_ENV === "development",
    isHttps: isCookieSecure(request.headers),
    allowsFacebookSignIn: isMetaSignInPage(pathname),
    isPaymentPage: isPaymentPage(pathname),
  });
  requestHeaders.set(CSP_HEADER, policy);
  requestHeaders.set(NONCE_HEADER, nonce);
  // Only the proxy says which business a hosted chat page shows, and which
  // language a public page is in.
  requestHeaders.delete(HOSTED_CHAT_HEADER);
  const publicLocale = pathLocale(pathname);
  if (publicLocale) {
    requestHeaders.set(PATH_LOCALE_HEADER, publicLocale);
  } else {
    requestHeaders.delete(PATH_LOCALE_HEADER);
  }

  let newLocale: string | null = null;
  if (token && !request.cookies.has(LOCALE_COOKIE)) {
    newLocale =
      matchLocale(await accountLocale(token)) ??
      negotiateLocale(request.headers.get("accept-language")) ??
      DEFAULT_LOCALE;
    request.cookies.set(LOCALE_COOKIE, newLocale);
    requestHeaders.set("cookie", request.cookies.toString());
  } else if (publicLocale && !request.cookies.has(LOCALE_COOKIE)) {
    // A visitor who reads the site in Georgian signs up in Georgian.
    newLocale = publicLocale;
  }

  const response = NextResponse.next({ request: { headers: requestHeaders } });
  response.headers.set(CSP_HEADER, policy);
  // Where the policy's `report-to` group sends violation reports.
  response.headers.set(REPORTING_ENDPOINTS_HEADER, REPORTING_ENDPOINTS);
  if (isHostedChatPath(pathname)) {
    response.headers.set(ROBOTS_HEADER, NOINDEX);
  }
  if (isBookingPagePath(pathname)) {
    response.headers.set(ROBOTS_HEADER, NOINDEX);
    response.headers.set("referrer-policy", "no-referrer");
    response.headers.set("cache-control", "private, no-store");
  }
  if (newLocale) {
    response.cookies.set(LOCALE_COOKIE, newLocale, localeCookieOptions(request.headers));
  }
  return response;
}

export const config = {
  matcher: ["/((?!api/|_next/|favicon\\.ico|icon\\.svg|robots\\.txt|.*\\.[a-zA-Z0-9]+$).*)"],
};
