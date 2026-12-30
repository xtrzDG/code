import { NextRequest } from "next/server";
import { afterEach, describe, expect, it, vi } from "vitest";

import { proxy } from "@/proxy";

import { CAMPAIGN_VISIT_PATH, campaignVisitOf, navigationCampaign, reportCampaignVisit, withLinkCampaign } from "./campaignVisit";

const SITE = "https://assistantworkshop.com";
const CHROME = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/537.36 Chrome/131.0 Safari/537.36";

function page(path: string, headers: Record<string, string> = {}, method = "GET"): NextRequest {
  return new NextRequest(`${SITE}${path}`, { method, headers });
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

describe("a campaign visit", () => {
  it("is a public page opened by a link with a ref code or utm values", () => {
    const visit = campaignVisitOf(
      page("/en/for/hotel?ref=hotel-tbilisi-7&utm_source=cold-email&utm_campaign=december&src=qr", {
        referer: "https://mail.google.com/mail/u/0/#inbox/abc?x=1",
        "cf-ipcountry": "ge",
        "user-agent": `${CHROME}\u0007`,
        "x-forwarded-for": "203.0.113.9",
        cookie: "aw_consent=1.granted",
      }),
      200,
    );

    expect(visit).toEqual({
      path: "/en/for/hotel",
      referral_code: "hotel-tbilisi-7",
      utm_source: "cold-email",
      utm_campaign: "december",
      referrer_host: "mail.google.com",
      country_code: "GE",
      user_agent: CHROME,
    });
  });

  it("keeps no unknown country, cuts the browser to 300 characters and checks the values", () => {
    const visit = campaignVisitOf(
      page("/ru?utm_medium=email&ref=bad%20code", { "cf-ipcountry": "XX", "user-agent": "x".repeat(400) }),
      200,
    );

    expect(visit).toEqual({ path: "/ru", utm_medium: "email", user_agent: "x".repeat(300) });
    expect(campaignVisitOf(page("/ka?ref=a", { "cf-ipcountry": "T1" }), 200)?.country_code).toBeUndefined();
  });

  it("is not counted for other pages, redirects, prefetches, other methods or links without a campaign", () => {
    const skipped: [NextRequest, number][] = [
      [page("/en"), 200],
      [page("/en?src=qr"), 200],
      [page("/?ref=a"), 200],
      [page("/login?ref=a"), 200],
      [page("/b/biz_1/inbox?ref=a"), 200],
      [page("/c/cafe?ref=a"), 200],
      [page("/en?ref=a"), 307],
      [page("/en?ref=a", { rsc: "1" }), 200],
      [page("/en?ref=a", { "next-router-prefetch": "1" }), 200],
      [page("/en?ref=a", { purpose: "prefetch" }), 200],
      [page("/en?ref=a", {}, "HEAD"), 200],
    ];
    for (const [request, status] of skipped) {
      expect(campaignVisitOf(request, status), request.url).toBeNull();
    }
  });

  it("goes to the API with the trusted address, never failing the page", async () => {
    vi.stubEnv("BACKEND_URL", "http://api.internal");
    vi.stubEnv("TRUSTED_PROXY_HOPS", "1");
    const fetched = vi.fn(async (_url: string, _init: RequestInit) => new Response(null, { status: 202 }));
    vi.stubGlobal("fetch", fetched);

    await reportCampaignVisit({ path: "/en", referral_code: "a" }, new Headers({ "x-forwarded-for": "198.51.100.1, 203.0.113.9" }));

    const [url, init] = fetched.mock.calls[0]!;
    expect(url).toBe(`http://api.internal${CAMPAIGN_VISIT_PATH}`);
    expect(init.method).toBe("POST");
    expect(JSON.parse(String(init.body))).toEqual({ path: "/en", referral_code: "a" });
    const headers = new Headers(init.headers);
    expect(headers.get("x-forwarded-for")).toBe("203.0.113.9");
    expect(headers.get("content-type")).toBe("application/json");
    expect(headers.get("cookie")).toBeNull();

    vi.stubGlobal("fetch", vi.fn(async () => Promise.reject(new Error("down"))));
    await expect(reportCampaignVisit({ path: "/en", referral_code: "a" }, new Headers())).resolves.toBeUndefined();
  });

  it("is reported by the proxy beside the page", async () => {
    vi.stubEnv("BACKEND_URL", "http://api.internal");
    const fetched = vi.fn(async (_url: string, _init: RequestInit) => new Response(null, { status: 202 }));
    vi.stubGlobal("fetch", fetched);
    const waited: Promise<unknown>[] = [];

    const response = await proxy(page("/en?ref=hotel-tbilisi-7"), {
      waitUntil: (promise: Promise<unknown>) => waited.push(promise),
    } as never);
    await Promise.all(waited);

    expect(response.status).toBe(200);
    expect(waited).toHaveLength(1);
    expect(fetched.mock.calls.map(([url]) => url)).toEqual([`http://api.internal${CAMPAIGN_VISIT_PATH}`]);
  });
});

describe("a campaign link's values on the way to sign in", () => {
  it("come from the request itself, else from the public page linked from", () => {
    expect(navigationCampaign(page("/create?ref=a&utm_source=b&next=x")).toString()).toBe("utm_source=b&ref=a");
    expect(navigationCampaign(page("/create", { referer: `${SITE}/en/for/hotel?ref=hotel-7&country=GE` })).toString()).toBe(
      "ref=hotel-7",
    );
    expect(navigationCampaign(page("/create", { referer: "https://evil.example/en?ref=x" })).toString()).toBe("");
    expect(navigationCampaign(page("/create", { referer: `${SITE}/b/biz_1?ref=x` })).toString()).toBe("");
    expect(navigationCampaign(page("/create", { referer: "not a url" })).toString()).toBe("");
  });

  it("are added to the address without replacing what it has", () => {
    const target = withLinkCampaign(new URL(`${SITE}/login?ref=own`), new URLSearchParams("ref=other&utm_source=s"));
    expect(target.search).toBe("?ref=own&utm_source=s");
  });

  it("follow a visitor without a session to the sign-in page", async () => {
    const created = await proxy(page("/create", { referer: `${SITE}/en?ref=hotel-7&utm_campaign=december` }));
    expect(created.status).toBe(307);
    expect(created.headers.get("location")).toBe(`${SITE}/login?next=%2Fcreate&utm_campaign=december&ref=hotel-7`);

    const signIn = await proxy(page("/login", { referer: `${SITE}/ru?ref=hotel-7` }));
    expect(signIn.status).toBe(307);
    expect(signIn.headers.get("location")).toBe(`${SITE}/login?ref=hotel-7`);

    const carried = await proxy(page("/login?ref=hotel-7", { referer: `${SITE}/ru?ref=hotel-7` }));
    expect(carried.status).toBe(200);
  });
});
