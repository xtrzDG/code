import { describe, expect, it } from "vitest";

import { dropTracesSampleRate, NO_PERSONAL_DATA, readDsn, readRelease, serverOptions } from "./options";
import { scrubEvent } from "./scrub";

const DSN = "https://key@o1.ingest.de.sentry.io/42";

describe("monitoring options", () => {
  it("sends nothing without a DSN", () => {
    expect(serverOptions({})).toBeNull();
    expect(readDsn({ SENTRY_DSN: "  " })).toBeNull();
  });

  it("names the release and the environment, and scrubs every event", () => {
    const options = serverOptions({ SENTRY_DSN: DSN, NODE_ENV: "production", RENDER_GIT_COMMIT: "4718714" });

    expect(options).toEqual({
      dsn: DSN,
      environment: "production",
      release: "4718714",
      dataCollection: NO_PERSONAL_DATA,
      beforeSend: scrubEvent,
    });
  });

  it("names no sample rate, whatever the environment asks", () => {
    const options = serverOptions({ SENTRY_DSN: DSN, SENTRY_TRACES_SAMPLE_RATE: "1" });

    // Sentry 11 sends a traced request's spans (addresses, IP addresses,
    // headers, cookies) without any beforeSend: tracing stays off (the
    // variable itself is dropped in instrumentation.ts).
    expect(options).not.toHaveProperty("tracesSampleRate");
    expect(options).not.toHaveProperty("tracesSampler");
    expect(options).not.toHaveProperty("beforeSendTransaction");
  });

  it("drops the variable Sentry would read a sample rate from", () => {
    // With no rate in the options, Sentry reads it and traces after all.
    const env: Record<string, string | undefined> = { SENTRY_DSN: DSN, SENTRY_TRACES_SAMPLE_RATE: "0" };

    expect(dropTracesSampleRate(env)).toBe(true);
    expect(env).toEqual({ SENTRY_DSN: DSN });
    expect(dropTracesSampleRate(env)).toBe(false);
  });

  it("collects nothing about the people behind a request", () => {
    // Sentry 11 ignores sendDefaultPii and collects all of this by default.
    expect(NO_PERSONAL_DATA).toEqual({
      userInfo: false,
      cookies: false,
      httpHeaders: false,
      httpBodies: [],
      urlQueryParams: false,
      graphQL: { document: false, variables: false },
      genAI: { inputs: false, outputs: false },
      mcp: { inputs: false, outputs: false },
      databaseQueryData: false,
      queues: false,
      stackFrameVariables: false,
      frameContextLines: 5,
    });
  });

  it("prefers APP_RELEASE and falls back on the production environment", () => {
    expect(readRelease({ APP_RELEASE: "2026.10.1", RENDER_GIT_COMMIT: "4718714" })).toBe("2026.10.1");
    expect(readRelease({})).toBeUndefined();
    expect(serverOptions({ SENTRY_DSN: "https://key@sentry.example/1" })?.environment).toBe("production");
  });
});
