import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const sentry = vi.hoisted(() => ({ init: vi.fn(), captureRequestError: vi.fn() }));
vi.mock("@sentry/nextjs", () => sentry);

const DSN = "https://key@o1.ingest.de.sentry.io/42";

async function freshRegister(): Promise<() => Promise<void>> {
  vi.resetModules();
  return (await import("./instrumentation")).register;
}

describe("server instrumentation", () => {
  beforeEach(() => {
    sentry.init.mockClear();
    vi.spyOn(console, "warn").mockImplementation(() => undefined);
  });

  afterEach(() => {
    vi.unstubAllEnvs();
    vi.restoreAllMocks();
  });

  it("never traces, even when the environment names a sample rate", async () => {
    vi.stubEnv("NEXT_RUNTIME", "nodejs");
    vi.stubEnv("SENTRY_DSN", DSN);
    // At "0" too, Sentry traced every request whose caller said its trace
    // was sampled; with no rate in the options it reads this variable.
    vi.stubEnv("SENTRY_TRACES_SAMPLE_RATE", "0");
    // Sentry reads the variable while it starts: it must be gone by then.
    let rateWhenSentryStarts: string | undefined = "init not called";
    sentry.init.mockImplementationOnce(() => {
      rateWhenSentryStarts = process.env.SENTRY_TRACES_SAMPLE_RATE;
    });

    await (await freshRegister())();

    expect(sentry.init).toHaveBeenCalledTimes(1);
    const [options] = sentry.init.mock.calls[0] ?? [];
    expect(options).toMatchObject({ dsn: DSN });
    expect(options).not.toHaveProperty("tracesSampleRate");
    expect(options).not.toHaveProperty("tracesSampler");
    expect(rateWhenSentryStarts).toBeUndefined();
    expect(process.env.SENTRY_TRACES_SAMPLE_RATE).toBeUndefined();
    expect(console.warn).toHaveBeenCalledWith(expect.stringContaining("SENTRY_TRACES_SAMPLE_RATE is ignored"));
  });

  it("starts Sentry quietly when no sample rate is named", async () => {
    vi.stubEnv("NEXT_RUNTIME", "nodejs");
    vi.stubEnv("SENTRY_DSN", DSN);
    vi.stubEnv("SENTRY_TRACES_SAMPLE_RATE", undefined);

    await (await freshRegister())();

    expect(sentry.init).toHaveBeenCalledTimes(1);
    expect(console.warn).not.toHaveBeenCalled();
  });

  it("loads nothing without a DSN or outside Node", async () => {
    vi.stubEnv("NEXT_RUNTIME", "edge");
    vi.stubEnv("SENTRY_DSN", DSN);
    await (await freshRegister())();
    vi.stubEnv("NEXT_RUNTIME", "nodejs");
    vi.stubEnv("SENTRY_DSN", "");
    await (await freshRegister())();

    expect(sentry.init).not.toHaveBeenCalled();
  });
});
