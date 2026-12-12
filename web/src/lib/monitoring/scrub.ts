/**
 * What the cabinet sends to Sentry: no request (cookies, headers, bodies,
 * query strings), no user, no breadcrumbs (they hold what owners typed), no
 * extra data (a rejected plain object arrives whole there) and no request
 * path. Error texts and error names lose every query and fragment that
 * follows a path, and their e-mail addresses (percent-encoded and beyond
 * ASCII too), phone numbers, long keys and the keys of guests' booking links
 * (/r/{token}) and of notification links (/n/{token}) are masked; the ids by
 * which the API's own events are found (a request's, a business's, a
 * conversation's) stay. The files of stack frames and transaction names lose
 * their query, fragment and link keys.
 */

import { withoutBookingToken } from "../bookingPage/paths";

// The "@" of an address (also "%40", percent-encoded, and the full-width
// "＠" and "﹫") and its domain, in which ideographic and full-width full
// stops are dots and joiners and soft hyphens belong to names. A domain is
// one run of such characters, read fast at any length; or, percent-encoded,
// up to 1,024 of them and "%XX" escapes, never "%40" (a domain's 253
// characters are at most 1,012 encoded bytes), and so is an encoded
// top-level domain. That group is bounded because Safari's regexp engine is
// not: past some 63,800 repetitions of a group in one match it slows down,
// and past about a million it reports no match, without an error. Two
// domains never overlap, so each is read once; the local part before one is
// found by walking back (`withoutEmails`).
const ADDRESS_TAIL =
  /(?:[@\uFF20\uFE6B]|%40)(?:[\p{L}\p{M}\p{N}.\u3002\uFF0E\uFF61\u200C\u200D\u00AD-]+|(?:[\p{L}\p{M}\p{N}.\u3002\uFF0E\uFF61\u200C\u200D\u00AD-]|%(?!40)[\dA-Fa-f]{2}){1,1024})[.\u3002\uFF0E\uFF61](?:[\p{L}\p{M}]{2,}|(?:%(?!40)[\dA-Fa-f]{2}){2,1024})/gu;
// What the local part of an address is written with ("o'brien" too).
const LOCAL_PART_CHARACTER = /^[\p{L}\p{M}\p{N}._%+'\u200C\u200D\u00AD-]$/u;
// Seven or more digits, with the separators phone numbers are written with.
const PHONE_PATTERN = /\+?\d[\d\s().-]{5,}\d/g;
// A notification link (`/n/{token}`) names a business and a page in it.
const NOTIFICATION_KEY_IN_PATH = /(\/n\/)[^/?#\s"']+/g;
// 32 or more letters and digits in one run: a key, a token or a secret.
const LONG_KEY = /(?<![\w-])(?=[\w-]*\d)(?=[\w-]*[A-Za-z])[\w-]{32,}(?![\w-])/g;
// Kept: a bare lower-case UUID (a request's id, among others), and the ids
// of a business and a conversation, by which an error is found in the API's
// own events too. Every other prefixed id is masked: some name a step of a
// sign-in (`mfa_challenge_<uuid>`), and a name may stand before an id.
const API_ID = /(?<![\w-])((?:business_|conversation_)?[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})(?![\w-])/;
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

/** The character that ends at `index` (both halves of a surrogate pair). */
function characterBefore(text: string, index: number): string {
  const low = text.charCodeAt(index - 1);
  const high = text.charCodeAt(index - 2);
  const isPair = low >= 0xdc00 && low <= 0xdfff && high >= 0xd800 && high <= 0xdbff;
  return text.slice(isPair ? index - 2 : index - 1, index);
}

/**
 * Every e-mail address as "[email]", its local part however long (up to a
 * character no address is written with). Each character is read once: a
 * local part is walked back no further than the address masked before it.
 */
function withoutEmails(text: string): string {
  let result = "";
  let copied = 0;
  for (const match of text.matchAll(ADDRESS_TAIL)) {
    const at = match.index;
    let start = at;
    while (start > copied) {
      const character = characterBefore(text, start);
      if (!LOCAL_PART_CHARACTER.test(character)) {
        break;
      }
      start -= character.length;
    }
    if (start < at) {
      result += `${text.slice(copied, start)}[email]`;
      copied = at + match[0].length;
    } else if (at === copied && copied > 0) {
      // Another domain right after a masked address ("a@b.cc@d.ee") is part of it.
      copied = at + match[0].length;
    }
  }
  return result + text.slice(copied);
}

/** Long keys and phone numbers masked, the API's ids kept whole. */
function withoutKeysOrNumbers(text: string): string {
  return text
    .split(API_ID)
    .map((part, index) => (index % 2 === 1 ? part : part.replace(LONG_KEY, "[key]").replace(PHONE_PATTERN, "[number]")))
    .join("");
}

export function redactText(text: string): string {
  return withoutKeysOrNumbers(withoutEmails(withoutLinkKeys(text).replace(WORD, withoutQuery)));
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
