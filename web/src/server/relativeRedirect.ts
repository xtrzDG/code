/**
 * A route handler's redirect whose Location is the path only
 * ("/login?next=%2Fadmin"), never an absolute address built from
 * `request.url`: behind the hosting proxy a route handler's URL is the
 * address the server listens on ("0.0.0.0:10000"), not the site's, and a
 * visitor sent there sees an error instead of the page. A relative Location
 * is resolved by the browser against the address it is on (RFC 9110,
 * 10.2.2), so it is right on every host the site answers on.
 *
 * Not for the proxy (proxy.ts): Next.js parses a proxy redirect's Location
 * as an absolute URL and itself makes it relative when it names the
 * request's host, so the proxy keeps `NextResponse.redirect(new URL(...,
 * request.url))`.
 */

import { NextResponse } from "next/server";

const TEMPORARY_REDIRECT = 307;

/** "/path?query#hash" of a path or URL: what Location may say. */
export function relativeLocation(target: string | URL): string {
  const url = typeof target === "string" ? new URL(target, "http://relative.invalid") : target;
  return `${url.pathname}${url.search}${url.hash}`;
}

/** A redirect to the target's path, query and hash on the host the browser is on. */
export function redirectTo(target: string | URL, status: number = TEMPORARY_REDIRECT): NextResponse {
  return new NextResponse(null, { status, headers: { location: relativeLocation(target) } });
}
