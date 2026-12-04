import * as Sentry from "@sentry/nextjs";
import { afterEach, describe, expect, it } from "vitest";

import { NO_PERSONAL_DATA } from "./options";

// The installed SDK itself, not a mock (instrumentation.test.ts mocks it):
// a switch a newer Sentry adds, even inside one of ours, is on unless set.
describe("Sentry's collection switches", () => {
  afterEach(async () => {
    await Sentry.close();
  });

  it("are the cabinet's own, none left to Sentry's defaults", () => {
    // No DSN: nothing is sent.
    const client = Sentry.init({ dataCollection: NO_PERSONAL_DATA, defaultIntegrations: false });

    expect(client?.getDataCollectionOptions()).toEqual({
      userInfo: false,
      cookies: false,
      httpHeaders: { request: false, response: false },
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
});
