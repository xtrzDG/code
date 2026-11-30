/**
 * What the cabinet sends to Sentry: no request (cookies, headers, bodies,
 * query strings), no user, no breadcrumbs (they hold what owners typed), no
 * extra data (a rejected plain object arrives whole there) and no request
 * path. Error texts, error names, the files of stack frames and transaction
 * names lose every query and fragment that follows a path, and their e-mail
 * addresses (percent-encoded and beyond ASCII too), phone numbers, long keys
 * and the keys of guests' booking links (/r/{token}) and of notification
 * links (/n/{token}) are masked. The ids of the API's records stay.
 */

import { withoutBookingToken } from "../bookingPage/paths";

// An address has at most 64 letters before its "@" (or "%40", percent-
// encoded). The bound keeps a long text one linear read (unbounded, a run
// without "@" was read again from each of its letters), and an address
// that directly follows another one is found too.
const EMAIL_PATTERN = /[\p{L}\p{M}\p{N}._%+-]{1,64}(?:@|%40)[\p{L}\p{M}\p{N}.-]+\.[\p{L}\p{M}]{2,}/gu;
// Seven or more digits, with the separators phone numbers are written with.
const PHONE_PATTERN = /\+?\d[\d\s().-]{5,}\d/g;
// A notification link (`/n/{token}`) names a business and a page in it.
const NOTIFICATION_KEY_IN_PATH = /(\/n\/)[^/?#\s"']+/g;
// 32 or more letters and digits in one run: a key, a token or a secret.
const LONG_KEY = /(?<![\w-])(?=[\w-]*\d)(?=[\w-]*[A-Za-z])[\w-]{32,}(?![\w-])/g;
// The id of a record of the API, a UUID, alone or after a name
// (`business_<uuid>`): no secret, the API's own events carry it, and an
// error is found by it. Upper-case, or 32 hex digits without dashes (the
// shape of some secrets), is not one.
const API_ID = /(?<![\w-])((?:[a-z]+_)*[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})(?![\w-])/;
const WORD = /\S+/g;
// A query or fragment, up to what closes an address inside a word (an
// address carries it percent-encoded) or the word's end.
const QUERY = /[?#][^"<>]*/g;

interface MonitoringFrame {
  filename?: string;
  abs_path?: string;
  vars?: unknown;
}

interface MonitoringException {
  type?: string;
  value?: string;
  stacktrace?: { frames?: MonitoringFrame[] };
}

export interface MonitoringEvent {
  request?: unknown;
  user?: unknown;
  breadcrumbs?: unknown;
  extra?: unknown;
  contexts?: Record<string, Record<string, unknown> | undefined>;
  message?: string;
  transaction?: string;
  exception?: { values?: MonitoringException[] };
}

/** "/r/AbC…" and "/n/AbC…" -> "/r/[token]" and "/n/[token]": the keys of booking and notification links. */
export function withoutLinkKeys(text: string): string {
  return withoutBookingToken(text).replace(NOTIFICATION_KEY_IN_PATH, "$1[token]");
}

/**
 * '{"a":"/x?q=Anna","b":"/y#t"}' -> '{"a":"/x","b":"/y"}': every query and
 * fragment after a word's first "/" carries what was searched, typed or
 * handed over. One pass over the word; "#441" without a path stays.
 */
function withoutQuery(word: string): string {
  const path = word.indexOf("/");
  return path < 0 ? word : word.slice(0, path) + word.slice(path).replace(QUERY, "");
}

/** Long keys and phone numbers masked, the API's ids kept whole. */
function withoutKeysOrNumbers(text: string): string {
  return text
    .split(API_ID)
    .map((part, index) => (index % 2 === 1 ? part : part.replace(LONG_KEY, "[key]").replace(PHONE_PATTERN, "[number]")))
    .join("");
}

export function redactText(text: string): string {
  return withoutKeysOrNumbers(withoutLinkKeys(text).replace(WORD, withoutQuery).replace(EMAIL_PATTERN, "[email]"));
}

/** "/r/AbC…?from=chat#x" -> "/r/[token]": an address without its query, fragment or link key. */
export function redactLocation(location: string): string {
  return withoutLinkKeys(location.split(/[?#]/)[0] ?? "");
}

function scrubException(exception: MonitoringException): void {
  if (typeof exception.type === "string") {
    exception.type = redactText(exception.type);
  }
  if (typeof exception.value === "string") {
    exception.value = redactText(exception.value);
  }
  for (const frame of exception.stacktrace?.frames ?? []) {
    // A function of the page's own inline script is filed under the page's address.
    if (typeof frame.filename === "string") {
      frame.filename = redactLocation(frame.filename);
    }
    if (typeof frame.abs_path === "string") {
      frame.abs_path = redactLocation(frame.abs_path);
    }
    delete frame.vars;
  }
}

/** The event without personal data; Sentry's `beforeSend`. */
export function scrubEvent<Event extends MonitoringEvent>(event: Event): Event {
  delete event.request;
  delete event.user;
  delete event.breadcrumbs;
  delete event.extra;
  // The route (`router_path`) stays; the address it was asked by goes.
  delete event.contexts?.nextjs?.request_path;
  if (typeof event.message === "string") {
    event.message = redactText(event.message);
  }
  if (typeof event.transaction === "string") {
    // A guest's booking address is the key to the booking.
    event.transaction = redactLocation(event.transaction);
  }
  for (const exception of event.exception?.values ?? []) {
    scrubException(exception);
  }
  return event;
}
