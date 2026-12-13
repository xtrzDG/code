import { act, screen, waitFor } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import { queryCache } from "@/api/queryCache";
import { answerGet, ok } from "@/test/fakeApi";
import { renderInLocale } from "@/test/render";

import { WhatsAppTestMessage } from "./WhatsAppTestMessage";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn() } }));

it("waits for a shareable number after connection and leaves normal visits alone", async () => {
  queryCache.clear();
  let deliver!: () => void;
  const ready = new Promise<void>((resolve) => { deliver = resolve; });
  answerGet(async () => {
    await ready;
    return ok({ links: [{ kind: "whatsapp", url: "https://wa.me/15550123" }] });
  });
  const props = { businessId: "biz_test" };
  const onShown = vi.fn();
  const view = renderInLocale(<WhatsAppTestMessage {...props} onShown={onShown} />);
  expect(screen.getByRole("status")).toBeTruthy();
  expect(onShown).not.toHaveBeenCalled();
  await act(async () => deliver());
  const link = await screen.findByRole("link");
  await waitFor(() => expect(document.activeElement).toBe(link));
  expect(onShown).toHaveBeenCalledOnce();
  view.unmount();

  renderInLocale(<WhatsAppTestMessage {...props} />);
  expect(await screen.findByRole("link")).toBeTruthy();
  expect(document.activeElement).toBe(document.body);
});
