/**
 * What the cabinet sends to Sentry: no request (cookies, headers, bodies,
 * query strings), no user, no breadcrumbs (they hold what owners typed), no
 * extra data (a rejected plain object arrives whole there) and no request
 * path. E-mail addresses, phone numbers, long keys, the keys of guests'
 * booking links (/r/{token}) and of notification links (/n/{token}), and
 * the query and fragment of every address are masked in error texts, error
 * names, the files of stack frames and transaction names.
 */

import { withoutBookingToken } from "../bookingPage/paths";

// Tried only where a run of such letters starts: a long run without "@"
// is then read once, not once per letter.
const EMAIL_PATTERN = /(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g;
// Seven or more digits, with the separators phone numbers are written with.
const PHONE_PATTERN = /\+?\d[\d\s().-]{5,}\d/g;
// A notification link (`/n/{token}`) names a business and a page in it.
const NOTIFICATION_KEY_IN_PATH = /(\/n\/)[^/?#\s"']+/g;
// 32 or more letters and digits in one run: a key, a token or a secret.
const LONG_KEY = /(?<![\w-])(?=[\w-]*\d)(?=[\w-]*[A-Za-z])[\w-]{32,}(?![\w-])/g;
const WORD = /\S+/g;
const QUERY_START = /[?#]/;
// What closes an address inside a word; an address carries it percent-encoded.
const ADDRESS_END = /["<>]/;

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
 * "(https://x/y?q=Anna#t)" -> "(https://x/y)": the query and fragment of an
 * address in a word carry what was searched, typed or handed over. One pass
 * over the word, whatever it holds; "#441" without a path stays.
 */
function withoutQuery(word: string): string {
  const path = word.indexOf("/");
  if (path < 0) {
    return word;
  }
  const query = word.slice(path).search(QUERY_START);
  if (query < 0) {
    return word;
  }
  const start = path + query;
  const end = word.slice(start).search(ADDRESS_END);
  return word.slice(0, start) + (end < 0 ? "" : word.slice(start + end));
}

export function redactText(text: string): string {
  return withoutLinkKeys(text)
    .replace(WORD, withoutQuery)
    .replace(EMAIL_PATTERN, "[email]")
    .replace(LONG_KEY, "[key]")
    .replace(PHONE_PATTERN, "[number]");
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
