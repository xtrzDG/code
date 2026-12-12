import { describe, expect, it } from "vitest";

import { redactLocation, redactText, scrubEvent, type MonitoringEvent } from "./scrub";

const BOOKING_KEY = "AbCdEfGhIjKlMnOpQrStUvWxYz0123456789_-AbCdEf";
const NOTIFICATION_KEY = `Ag${"A".repeat(70)}`;
const RECORD_ID = "0af76519-16cd-43dd-8448-eb211c80319c";

describe("scrubEvent", () => {
  it("drops the request, the user and the breadcrumbs", () => {
    const event: MonitoringEvent = {
      request: { cookies: { aw_session: "secret" }, data: "body" },
      user: { email: "owner@example.com" },
      breadcrumbs: [{ message: "typed something" }],
      transaction: "/b/[businessId]/conversations?search=Anna",
    };

    const scrubbed = scrubEvent(event);

    expect(scrubbed).toEqual({ transaction: "/b/[businessId]/conversations" });
  });

  it("drops the extra data, where a rejected plain object arrives whole", () => {
    const event: MonitoringEvent = {
      extra: { __serialized__: { email: "anna@example.com", card: "4111111111111111", token: "t0k3n" } },
      exception: { values: [{ type: "Error", value: "Object captured as exception with keys: card, email, token" }] },
    };

    scrubEvent(event);

    expect(event).not.toHaveProperty("extra");
  });

  it("keeps the route of a server error but not the address it was asked by", () => {
    const event: MonitoringEvent = {
      contexts: {
        nextjs: {
          request_path: `/r/${BOOKING_KEY}?email=anna%40example.com`,
          router_kind: "App Router",
          router_path: "/r/[token]",
          route_type: "render",
        },
        trace: { trace_id: "0af7651916cd43dd8448eb211c80319c" },
      },
    };

    scrubEvent(event);

    expect(event.contexts).toEqual({
      nextjs: { router_kind: "App Router", router_path: "/r/[token]", route_type: "render" },
      trace: { trace_id: "0af7651916cd43dd8448eb211c80319c" },
    });
  });

  it("masks e-mail addresses and phone numbers in error texts and names", () => {
    const event: MonitoringEvent = {
      message: "Could not invite anna@example.com",
      exception: {
        values: [{ value: "Booking for +995 599 12-34-56 failed" }, { type: "Owner anna@example.com", value: "x" }, {}],
      },
    };

    scrubEvent(event);

    expect(event.message).toBe("Could not invite [email]");
    expect(event.exception?.values?.[0]?.value).toBe("Booking for [number] failed");
    expect(event.exception?.values?.[1]?.type).toBe("Owner [email]");
  });

  it("masks the keys of guests' booking links", () => {
    const event: MonitoringEvent = {
      transaction: `/r/${BOOKING_KEY}`,
      message: `GET /api/backend/v1/public/bookings/${BOOKING_KEY}/slots failed`,
    };

    scrubEvent(event);

    expect(event.transaction).toBe("/r/[token]");
    expect(event.message).toBe("GET /api/backend/v1/public/bookings/[token]/slots failed");
  });

  it("masks the key of a notification link in the name the server gives a request", () => {
    const event: MonitoringEvent = { transaction: `GET /n/${NOTIFICATION_KEY}` };

    scrubEvent(event);

    expect(event.transaction).toBe("GET /n/[token]");
  });

  it("files a page's inline script under the page's address without its query or keys", () => {
    const frames = [
      { filename: `https://app.example.com/r/${BOOKING_KEY}?token=t0k3n#x`, abs_path: "https://app.example.com/n/k3y?a=1" },
      { filename: "https://app.example.com/_next/static/chunks/1b45dokbfzl1h.js", vars: { card: "4111111111111111" } },
    ];
    const event: MonitoringEvent = { exception: { values: [{ value: "boom", stacktrace: { frames } }] } };

    scrubEvent(event);

    expect(frames).toEqual([
      { filename: "https://app.example.com/r/[token]", abs_path: "https://app.example.com/n/[token]" },
      { filename: "https://app.example.com/_next/static/chunks/1b45dokbfzl1h.js" },
    ]);
  });
});

describe("redactText", () => {
  it("keeps short numbers such as statuses and counts", () => {
    expect(redactText("HTTP 503 after 3 tries")).toBe("HTTP 503 after 3 tries");
    expect(redactText("Minified React error #441; visit https://react.dev/errors/441?args[]=Anna")).toBe(
      "Minified React error #441; visit https://react.dev/errors/441",
    );
  });

  it("drops the query and fragment of addresses", () => {
    expect(redactText("Could not load https://app.example.com/login?next=/b/x&email=a#token=t0k3n (retry)")).toBe(
      "Could not load https://app.example.com/login (retry)",
    );
    expect(redactText("GET /api/backend/v1/contacts?search=Anna%20Rossi failed")).toBe(
      "GET /api/backend/v1/contacts failed",
    );
    expect(redactText('Unexpected body {"next":"/b/x?q=O\'Brien","n":1}')).toBe('Unexpected body {"next":"/b/x","n":1}');
    expect(redactText("(see https://app.example.com/c/demo?q=(Anna)Rossi)")).toBe("(see https://app.example.com/c/demo");
    // Every address of a word, not only the first.
    expect(redactText('Unexpected body {"a":"/x?q=1","b":"/y?email=anna%40example.com&phone=%2B995599123456"}')).toBe(
      'Unexpected body {"a":"/x","b":"/y"}',
    );
    expect(redactText('{"a":"/x?q=1","b":"/y#Anna","c":"/z?search=Rossi"}')).toBe('{"a":"/x","b":"/y","c":"/z"}');
  });

  it("masks every e-mail address: joined to another, long, percent-encoded or beyond ASCII", () => {
    expect(redactText("invite failed for anna@example.com%2Cbob@example.org")).toBe("invite failed for [email][email]");
    expect(redactText("a@example.com+b@example.org-c@example.net_d@example.io")).toBe("[email][email][email][email]");
    expect(redactText("GET /api/backend/v1/contacts/anna.rossi%40example.com failed")).toBe(
      "GET /api/backend/v1/contacts/[email] failed",
    );
    expect(redactText("Bad form: email=anna%40example.com&plan=pro")).toBe("Bad form: email=[email]&plan=pro");
    expect(redactText("josé@example.com anna@münchen.de иван@пример.рф anna.müller@example.de")).toBe(
      "[email] [email] [email] [email]",
    );
    expect(redactText(`invite failed for ${"giovanni.battista.rossi.".repeat(3)}roma@gmail.com`)).toBe("invite failed for [email]");
    expect(redactText("invite failed for mario.d'angelo@example.it and 𠮷田.花子@example.jp")).toBe(
      "invite failed for [email] and [email]",
    );
    // A second domain right after an address belongs to it.
    expect(redactText("a@b.cc@d.ee anna@example.com%40example.org")).toBe("[email] [email]");
    // Typed with East Asian input methods, and with a joiner inside a name.
    expect(redactText("anna＠example.com, anna@example。com, علی\u200cرضا@example.com")).toBe("[email], [email], [email]");
    // As encodeURIComponent and the URL parser write them.
    expect(redactText("GET /contacts/anna%40m%C3%BCnchen.de and /contacts/%D0%B8%D0%B2%D0%B0%D0%BD@%D0%BF.%D1%80%D1%84")).toBe(
      "GET /contacts/[email] and /contacts/[email]",
    );
    expect(redactText("width 100%40px; see @sentry/nextjs or a%20b.txt")).toBe("width 100%40px; see @sentry/nextjs or a%20b.txt");
  });

  it("masks long keys and the keys of notification links", () => {
    expect(redactText("client secret seti_1Nv2Abc3Def4Ghi5Jkl6_secret_Mno7Pqr8Stu9 refused")).toBe(
      "client secret [key] refused",
    );
    expect(redactText("GET /n/AQIDBAUGBwgJCgsMDQ4PEA failed")).toBe("GET /n/[token] failed");
    expect(redactText("Cannot read properties of undefined (reading 'businessId')")).toBe(
      "Cannot read properties of undefined (reading 'businessId')",
    );
  });

  it("keeps the ids by which the API's own events are found: a request's, a business's, a conversation's", () => {
    const text = `Request ${RECORD_ID}: conversation_${RECORD_ID} of business_1b2c3d4e-5f60-4718-8293-a4b5c6d7e8f9 not found`;
    expect(redactText(text)).toBe(text);
    expect(redactText(`GET /api/backend/v1/businesses/business_${RECORD_ID}/inbox failed for +995 599 12-34-56`)).toBe(
      `GET /api/backend/v1/businesses/business_${RECORD_ID}/inbox failed for [number]`,
    );
    // Shaped like a secret, not like one of those: upper-case, without dashes, glued to more letters.
    expect(redactText(`${RECORD_ID.toUpperCase()} ${"0af76519".repeat(4)} x${RECORD_ID} ${RECORD_ID}x`)).toBe("[key] [key] [key] [key]");
    // Any other id: a step of a sign-in is a credential, and a name may come before an id.
    expect(redactText(`{"mfa_challenge_id":"mfa_challenge_${RECORD_ID}"} anna_rossi_${RECORD_ID}.pdf`)).toBe(
      '{"mfa_challenge_id":"[key]"} [key].pdf',
    );
  });
});

describe("redaction of long texts", () => {
  it("reads each text once, whatever it holds", () => {
    const started = performance.now();
    for (const text of [
      "a".repeat(100_000),
      "a1-".repeat(30_000),
      "/a=".repeat(30_000),
      "http://".repeat(15_000),
      `${"x".repeat(64)}@${"a-".repeat(50_000)}`,
      "a%40".repeat(25_000),
      '/?"'.repeat(30_000),
      "a_".repeat(50_000),
      // A character beyond Latin-1 makes the whole text two bytes a character.
      `${"a".repeat(400_000)}’`,
      "Ж".repeat(200_000),
      `${("%40" + "a1.".repeat(20)).repeat(6_400)}’`,
      `${"x".repeat(200_000)}@${"a.".repeat(100_000)}’`,
      `@${"a".repeat(200_000)}`,
    ]) {
      redactText(text);
      redactLocation(text);
    }

    // Each pattern may only try where a run starts, and an address is found
    // from its "@": tried at every letter, these took over 5 s together.
    expect(performance.now() - started).toBeLessThan(1_000);
    // Each local part is walked back no further than the address before it.
    const chained = `${"a".repeat(50_000)}${"%40b.cc".repeat(2_000)}`;
    const walked = performance.now();
    expect(redactText(chained)).toBe("[email]");
    expect(performance.now() - walked).toBeLessThan(500);
    expect(redactText(`${"x".repeat(50_000)} anna@example.com`)).toBe(`${"x".repeat(50_000)} [email]`);
  });
});

describe("redactLocation", () => {
  it("keeps the path without its query, fragment or link key", () => {
    expect(redactLocation("GET /b/[businessId]/inbox?search=Anna")).toBe("GET /b/[businessId]/inbox");
    expect(redactLocation(`/r/${BOOKING_KEY}#fragment`)).toBe("/r/[token]");
  });
});
