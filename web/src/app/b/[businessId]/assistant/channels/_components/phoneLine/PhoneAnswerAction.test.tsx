import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { queryCache } from "@/api/queryCache";
import { answerGet, ok, pending } from "@/test/fakeApi";
import { renderInLocale, textsIn } from "@/test/render";

import { PhoneAnswerAction } from "./PhoneAnswerAction";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn() } }));

it("gets first-launch consent, publishes and attaches the paid number from the same screen", async () => {
  queryCache.clear();
  const { t } = textsIn("en");
  const user = userEvent.setup();
  const posts: string[] = [];
  let stage: string | null = null;
  const agreement = { is_current_version_accepted: false, current_document_version: "1", document_url: null };
  answerGet((path) => {
    if (path.endsWith("/dpa")) return ok(agreement);
    if (path.endsWith("/assistant/apply")) return ok({ stage });
    return pending();
  });
  vi.mocked(api.POST).mockImplementation(((path: string) => {
    posts.push(path);
    if (path.endsWith("/dpa")) return ok({ ...agreement, is_current_version_accepted: true });
    if (path.endsWith("/assistant/apply")) {
      stage = "live";
      return ok({ stage });
    }
    return ok({});
  }) as never);
  renderInLocale(<PhoneAnswerAction businessId="biz_test" action="publish" />);
  const activate = await screen.findByRole("button", { name: t("phoneNumbers.panel.publishToAnswer") });
  await user.click(activate);
  expect(await screen.findByText(t("tunnelLaunch.launch.agreementRequired"))).toBeTruthy();
  expect(posts).toEqual([]);
  await user.click(screen.getByRole("checkbox"));
  await user.click(activate);
  await vi.waitFor(() => expect(posts).toEqual([
    "/v1/businesses/{business_id}/dpa",
    "/v1/businesses/{business_id}/assistant/apply",
    "/v1/businesses/{business_id}/phone-line/answer",
  ]));
});
