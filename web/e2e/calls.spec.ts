/**
 * Settings → Calls: the owner turns text-backs on with a WhatsApp template
 * (a name Meta would refuse is caught first) and sees what a caller who
 * did not get through would get; recording stays off until the owner
 * turns it on, and transfers wait for the owner's confirmation of the
 * staff notice; the latest text-backs list each caller
 * with what was sent; the call card shows the summary in the reader's
 * language. Missed calls only come from the telephony line, so the list
 * and the card are served by the test.
 */

import type { Page } from "@playwright/test";

import type { Schema } from "../src/api/types";

import { nextSave, savedHint } from "./support/autosave";
import { expect, test } from "./support/fixtures";
import { en } from "./support/messages";
import { CONVERSATION_ID, cardWithCalls, openCard, openDetails, serveCard } from "./support/conversation-card";

const calls = en.callSettings;

async function serveTextBacks(page: Page, items: Schema<"TextBackView">[]): Promise<void> {
  await page.route("**/api/backend/v1/businesses/*/text-backs*", (route) =>
    route.fulfill({ json: { items, next_cursor: null } satisfies Schema<"TextBackPage"> }),
  );
}

test("the owner turns text-backs on and the settings stay", async ({ page, owner }) => {
  await page.goto(`/b/${owner.businessId}/settings/calls`);

  await expect(page.getByRole("heading", { name: calls.summaries.title })).toBeVisible();
  await expect(page.getByRole("switch", { name: calls.summaries.toggle })).toHaveAttribute("aria-checked", "true");
  await expect(page.getByText(calls.textBack.readiness.off)).toBeVisible();
  await expect(page.getByText(calls.history.empty)).toBeVisible();

  // No Save button: each change saves itself.
  await expect(page.getByRole("button", { name: en.common.save, exact: true })).toHaveCount(0);
  const switched = nextSave(page, "/call-settings");
  await page.getByRole("switch", { name: calls.textBack.toggle }).click();
  await switched;
  // No WhatsApp number and no SMS provider on this platform: nothing can go yet, and SMS is no way out.
  await expect(page.getByText(calls.textBack.readiness.noneWithoutSms)).toBeVisible();
  // A name Meta would refuse is not saved; the field says why.
  await page.getByLabel(calls.textBack.template).fill("Missed call");
  await expect(page.getByText(calls.textBack.templateInvalid)).toBeVisible();

  const named = nextSave(page, "/call-settings");
  await page.getByLabel(calls.textBack.template).fill("missed_call_text_back");
  await expect(page.getByText(calls.textBack.templateInvalid)).toBeHidden();
  await named;
  await expect(savedHint(page, en.formFields.autosave.saved)).toBeVisible();

  await page.reload();
  await expect(page.getByRole("switch", { name: calls.textBack.toggle })).toHaveAttribute("aria-checked", "true");
  await expect(page.getByLabel(calls.textBack.template)).toHaveValue("missed_call_text_back");
  // The template text to register, with the business name as its parameter.
  await expect(page.getByText(/You called us and we could not answer/).first()).toBeVisible();
});

test("the SMS fallback waits for messages to missed callers, then says why SMS cannot be sent", async ({ page, owner }) => {
  await page.goto(`/b/${owner.businessId}/settings/calls`);
  const sms = page.getByRole("switch", { name: calls.textBack.sms });
  await expect(page.getByRole("switch", { name: calls.textBack.toggle })).toHaveAttribute("aria-checked", "false");
  await expect(sms).toBeDisabled();
  await expect(sms).toHaveAccessibleDescription(calls.textBack.smsNeedsTextBack);

  await page.getByRole("switch", { name: calls.textBack.toggle }).click();
  // This platform has no SMS provider (the suite blanks TWILIO_*): the switch stays off, with the reason.
  await expect(sms).toBeDisabled();
  await expect(sms).toHaveAttribute("aria-checked", "false");
  await expect(sms).toHaveAccessibleDescription(calls.textBack.smsMissing);
});

test("switching text-backs off saves at once and offers Undo", async ({ page, owner }) => {
  await page.goto(`/b/${owner.businessId}/settings/calls`);
  const toggle = page.getByRole("switch", { name: calls.textBack.toggle });
  const switchedOn = nextSave(page, "/call-settings");
  await toggle.click();
  await switchedOn;

  const switchedOff = nextSave(page, "/call-settings");
  await toggle.click();
  await switchedOff;
  await expect(page.getByText(calls.textBack.turnedOff)).toBeVisible();

  const undone = nextSave(page, "/call-settings");
  await page.getByRole("button", { name: en.common.undo }).click();
  await undone;
  await expect(toggle).toHaveAttribute("aria-checked", "true");
  await page.reload();
  await expect(toggle).toHaveAttribute("aria-checked", "true");
});

test("recording and transfers to staff are off until the owner turns them on", async ({ page, owner }) => {
  await page.goto(`/b/${owner.businessId}/settings/calls`);
  const recording = page.getByRole("switch", { name: calls.recording.toggle });
  await expect(recording).toHaveAttribute("aria-checked", "false");
  // What callers hear, as the call's greeting says it: how to reach a person,
  // who is responsible for their data and where the privacy notice is, and
  // the recording once it is on.
  await expect(page.getByText(calls.recording.noticeOperator)).toBeVisible();
  await expect(
    page.getByText(calls.recording.noticePrivacy.replace("{business}", owner.businessName)),
  ).toBeVisible();
  await expect(page.getByText(calls.recording.noticeRecorded)).toHaveCount(0);

  const recorded = nextSave(page, "/call-settings");
  await recording.click();
  await recorded;
  await expect(page.getByText(calls.recording.noticeRecorded)).toBeVisible();
  const confirm = page.getByRole("switch", { name: calls.transfers.confirm });
  await expect(confirm).toHaveAttribute("aria-checked", "false");
  // Off by default: a caller who needs a person leaves a callback request.
  await expect(page.getByText(calls.transfers.readiness.off)).toBeVisible();
  const confirmed = nextSave(page, "/call-settings");
  await confirm.click();
  await confirmed;

  await page.reload();
  await expect(recording).toHaveAttribute("aria-checked", "true");
  await expect(confirm).toHaveAttribute("aria-checked", "true");
  const [confirmedPrefix = ""] = calls.transfers.confirmedOn.split("{date}");
  await expect(page.getByText(confirmedPrefix.trim())).toBeVisible();
});

test("the latest text-backs say what each caller got", async ({ page, owner }) => {
  const now = Date.now() * 1000;
  await serveTextBacks(page, [
    {
      id: "missed_call_00000000-0000-5000-8000-000000000001",
      reason: "busy",
      source: "pbx",
      caller_phone_number: "+995599111222",
      called_at: now - 60_000_000,
      language: "ka",
      status: "sent",
      channel: "whatsapp",
      conversation_id: CONVERSATION_ID,
      sent_at: now - 30_000_000,
    },
    {
      id: "missed_call_00000000-0000-5000-8000-000000000002",
      reason: "no_speech",
      source: "voice_platform",
      caller_phone_number: null,
      called_at: now - 600_000_000,
      language: "en",
      status: "skipped",
      skip_reason: "no_caller_number",
    },
  ]);

  await page.goto(`/b/${owner.businessId}/settings/calls`);

  const sent = page.getByRole("listitem").filter({ hasText: "+995599111222" });
  await expect(sent.getByText(calls.history.reasons.busy, { exact: false })).toBeVisible();
  await expect(sent.getByText(calls.history.statuses.sent, { exact: true })).toBeVisible();
  await expect(sent.getByText(calls.history.channels.whatsapp, { exact: true })).toBeVisible();
  await expect(sent.getByRole("link", { name: calls.history.openConversation })).toHaveAttribute(
    "href",
    `/b/${owner.businessId}/inbox/${CONVERSATION_ID}`,
  );
  const hidden = page.getByRole("listitem").filter({ hasText: calls.history.hiddenNumber });
  await expect(hidden.getByText(calls.history.statuses.skipped, { exact: true })).toBeVisible();
  await expect(
    hidden.getByText(calls.history.notSentBecause.replace("{reason}", calls.history.skipReasons.no_caller_number)),
  ).toBeVisible();
});

test("on a phone Settings → Calls fits the screen, the template texts folded into a row", async ({ page, owner }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`/b/${owner.businessId}/settings/calls`);

  const template = page.getByRole("button", { name: new RegExp(`^${calls.template.title}`) });
  await expect(template).toHaveAttribute("aria-expanded", "false");
  await expect(page.getByRole("heading", { name: calls.template.title })).toBeHidden();
  await template.click();
  await expect(page.getByRole("heading", { name: calls.template.title })).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(0);
});

test("the call card shows the summary in the reader's language", async ({ page, owner }) => {
  const card = cardWithCalls(owner.businessId, ["call_summarized"]);
  card.calls = (card.calls ?? []).map((call) => ({
    ...call,
    summaries: [
      { language: "ka", text: "სტუმარს ოთხკაციანი მაგიდა სურს." },
      { language: "en", text: "The caller wants a table for four on Saturday." },
    ],
  }));
  await serveCard(page, owner.businessId, card);

  await openCard(page, owner.businessId);
  await openDetails(page);

  await expect(page.getByText(en.conversations.calls.summary, { exact: true })).toBeVisible();
  await expect(page.getByText("The caller wants a table for four on Saturday.")).toBeVisible();
  await expect(page.getByText("სტუმარს ოთხკაციანი მაგიდა სურს.")).toHaveCount(0);
});

test("an unavailable summary leaves the owner the call transcript", async ({ page, owner }) => {
  const card = cardWithCalls(owner.businessId, ["call_no_summary"]);
  card.calls = (card.calls ?? []).map((call) => ({
    ...call,
    transcript: "Customer: A table for four, please.",
    summaries: [],
  }));
  await serveCard(page, owner.businessId, card);
  await openCard(page, owner.businessId);
  await openDetails(page);
  await expect(page.getByText(en.conversations.calls.summaryUnavailable)).toBeVisible();
  await page.getByText(en.conversations.calls.transcript, { exact: true }).click();
  await expect(page.getByText("Customer: A table for four, please.")).toBeVisible();
});
