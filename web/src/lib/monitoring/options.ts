/**
 * Sentry settings of the cabinet, from its environment: SENTRY_DSN (none:
 * nothing is sent) and the release (APP_RELEASE, on Render the commit it
 * built, RENDER_GIT_COMMIT). The cabinet reports errors, never traces:
 * Sentry 11 streams a traced request's spans (its address and query, the
 * visitor's IP address, headers, cookies, raw error texts) past any
 * `beforeSend`. So the options name no sample rate, and the variable Sentry
 * would read one from goes before it starts (`dropTracesSampleRate`).
 */

import type { NodeOptions } from "@sentry/nextjs";

import { scrubEvent } from "./scrub";

type Environment = Record<string, string | undefined>;

/** Browser errors go to the cabinet's own origin, which forwards them (CSP, ad blockers). */
export const TUNNEL_PATH = "/api/monitoring";
/**
 * The browser SDK addresses this placeholder, and the tunnel puts the
 * configured DSN in its place. (The DSN's public key is no secret: Sentry's
 * server SDK also names it in the `Server-Timing` header of pages.)
 */
export const TUNNEL_PLACEHOLDER_DSN = "https://public@monitoring.invalid/1";

/**
 * Nothing about the people behind a request, on the server and in the
 * browser. Sentry 11 collects users and IP addresses, cookies, headers,
 * bodies and query strings unless told not to here (it no longer reads
 * `sendDefaultPii`). Every switch is set here: one a newer Sentry adds is
 * on unless set, so a new one fails the typecheck (`Required`), and one
 * inside these objects fails dataCollection.test.ts, until it is set.
 */
export const NO_PERSONAL_DATA = {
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
  // Source lines around each server frame, from the server's own files, as
  // by default (the browser SDK runs without the integration that reads them).
  frameContextLines: 5,
} satisfies Required<NonNullable<NodeOptions["dataCollection"]>>;

export interface ServerMonitoringOptions {
  dsn: string;
  environment: string;
  release?: string;
  dataCollection: typeof NO_PERSONAL_DATA;
  beforeSend: typeof scrubEvent;
}

/**
 * With options that name no sample rate, Sentry reads one from this
 * variable and traces after all: at "0" too, every request whose caller
 * says its trace is sampled. Without it, nothing is traced. The API
 * decides which of the cabinet's calls it traces, unless the request to
 * the cabinet carried a trace decision (`sentry-trace` ending in -1 or -0):
 * the cabinet passes that on.
 */
const TRACES_SAMPLE_RATE_VARIABLE = "SENTRY_TRACES_SAMPLE_RATE";

/** Removes Sentry's sample-rate variable from `env`: true when it was set. */
export function dropTracesSampleRate(env: Environment): boolean {
  const wasSet = env[TRACES_SAMPLE_RATE_VARIABLE] !== undefined;
  delete env[TRACES_SAMPLE_RATE_VARIABLE];
  return wasSet;
}

export function readRelease(env: Environment): string | undefined {
  return env.APP_RELEASE?.trim() || env.RENDER_GIT_COMMIT?.trim() || undefined;
}

/** The DSN the cabinet reports to, or null when SENTRY_DSN is not set. */
export function readDsn(env: Environment): string | null {
  return env.SENTRY_DSN?.trim() || null;
}

/** Options of the server SDK, or null when Sentry is not configured. */
export function serverOptions(env: Environment): ServerMonitoringOptions | null {
  const dsn = readDsn(env);
  if (dsn === null) {
    return null;
  }
  // No tracesSampleRate or tracesSampler: with SENTRY_TRACES_SAMPLE_RATE
  // dropped too, tracing is off, and a request that says its trace is
  // sampled cannot turn it on. A sampler answering 0 would also stop it, but
  // it would tell the API that none of the cabinet's calls are traced.
  return {
    dsn,
    environment: env.NODE_ENV ?? "production",
    release: readRelease(env),
    dataCollection: NO_PERSONAL_DATA,
    beforeSend: scrubEvent,
  } satisfies NodeOptions;
}
