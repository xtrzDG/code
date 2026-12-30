import { readFile } from "node:fs/promises";
import type { Locator, Page } from "@playwright/test";
import { signInAsPlatformAdmin } from "./support/admin";
import { cashBookJourney } from "./support/cashBook";
import { seriousViolations } from "./support/axe";
import { API_URL, WEB_URL } from "./support/env";
import { expect, test } from "./support/fixtures";
import { en } from "./support/messages";

const words = en.documents;
const admin = "documents-admin@e2e.workshop.example";
// Synthetic PNGs of fixed dimensions select deterministic readings from the offline adapter.
const unavailable = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAC0lEQVR4nGNgQAYAAA4AAamRc7EAAAAASUVORK5CYII=", "base64");
const unreadable = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGNgYGAAAAAEAAH2FzhVAAAAAElFTkSuQmCC", "base64");
const disputed = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAIAAAD8GO2jAAAB8UlEQVR42u2UP4jiQBTGn2YtUguWWgesUy2IlZBSFC1EBa38A4oEkVgIsdJGEK20UFKIhYVgKouIiJDKSkQFBTsZbCSJimSukBP3OBbujoVbyFd98703/AZm5pkwxvCVMsMX6/sD3o7HoyiKg8HA6/VardbVagUAFEUhhB4hwzDtdlvXdY7jisViuVz+M4DNZotGo9vtNhqNptPper0OAJlMplarPUJd18/n8+12+7vn8Pa6MJlMvxgAGI/H1+v1crlMp9N/BQQCgWq1CgA+n+8VUKlU7vd7qVRCCLVaLQCIxWKvh/hEJuMfGIBvMCoA4HA48Dwvy/JisXgWJpNJPB7fbDbz+VwQBIIgHA5HLpd7VEej0XA4NJvNdru9UChIkiQIAsY4HA67XK4PBIzxer0+nU4ulwv/FEIolUo9kmazeblcdF1/f39/NvR6PYyxpmkejwdjzDCMqqqqqjIMgz8Knu4VkEgkEEKvCc/z/X7/dedyuaRputPpYIzdbvcjfJqnfnMHsiwrilKv1/f7vSiKuq7n83mn0+n3+589jUaDoqjZbNbtdgGAJElN0zRNI0nys1n0EE3TNE0DgCRJDMOEQiGEkMVi2e122WyW47hgMKgoSjKZJAgiEokAAMuy6XQaY8yyrDGLDIABMAD/IeAHOgdTYXcoNv0AAAAASUVORK5CYII=", "base64");
const agreeing = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAADAAAAAwCAIAAADYYG7QAAACBklEQVR42u3VMah5URwH8B+e4c7KyKzMd1I3k7qjiEHcYsItkiQGxcSibkwMdAcZDMqdDFeSMpkkFGXTySIu0j1v0F+3f//61/+9/+vVO9/pd37nnPoMp/PTYYzhO0UP3ywE9Le8HQ4HSZJ6vZ7b7TaZTMvlEgBsNhtC6NlkWbbZbKqqmsvl8vl8qVT6vyCz2cxx3Gaz4TiO53lBEAAgkUhUq9VnU1XV0+l0v9+/5vm/aRc6ne63AgCGw+Htdrter+Px+KtBPp+vUqkAgMfj0YLK5fLj8SgUCgihRqMBAOFwWIv+xOjIP0RABPTjRgcA7Pf7YrE4m83m8/lrYzQaRSKR9Xo9nU5FUTQYDFarNZVKPXcHg0G/39fr9RaLJZvNyrIsiiLGOBgMMgzzIRHGeLVaHY9HhmHwryCE4vH4s1Ov16/Xq6qqDofjdaDT6WCMFUVxuVwYY5ZlL5fL5XJhWRZ/LPCqtKBoNIoQ0naKxWK329XeXCwWNE23Wi2MsdPpfDZfxT/nD29oNpudz2dBEHa7nSRJqqpmMhm73e71el9narWazWabTCbtdhsAKIpSFEVRFIqiPnOWPUPTNE3TACDLMsuygUAAIWQ0GrfbbTKZzOVyfr//fD7HYjGDwRAKhQAgnU7zPI8xTqfTZJYREAEREAEREAEREAEREAEREAEREAH9aNA77U6zITSGsOAAAAAASUVORK5CYII=", "base64");

async function upload(page: Page, button: Locator, file: Buffer) {
  const chooser = page.waitForEvent("filechooser");
  await button.click();
  await (await chooser).setFiles({ name: "invoice.png", mimeType: "image/png", buffer: file });
}

async function download(page: Page, button: Locator) {
  const event = page.waitForEvent("download");
  await button.click();
  const file = await event;
  return { name: file.suggestedFilename(), data: await readFile((await file.path())!) };
}

for (const width of [390, 1440]) {
  test(`document exceptions, replacement, automatic acceptance, undo and accountant export at ${width}px`, async ({ page, request, owner }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.context().addCookies([{ name: "aw_theme", value: width === 390 ? "dark" : "light", url: WEB_URL }]);
    const adminToken = await signInAsPlatformAdmin(request, admin);
    const apiHeaders = { Authorization: `Bearer ${adminToken}` };
    const flag = `${API_URL}/v1/admin/feature-flags/accounting_documents`;
    await page.goto(`/b/${owner.businessId}/settings/documents`);
    await expect(page.getByText(words.unavailable)).toBeVisible();
    const changed = await request.put(flag, { headers: apiHeaders, data: {
      is_enabled: true, rollout_percent: 0, included_business_ids: [owner.businessId], excluded_business_ids: [], reason: "Offline documents",
    } });
    expect(changed.status(), await changed.text()).toBe(200);
    try {
      await page.goto(`/b/${owner.businessId}/settings`);
      const phone = width === 390;
      if (phone) await page.getByRole("button", { name: en.navigation.more, exact: true }).click();
      const navigation = phone
        ? page.getByRole("dialog", { name: en.navigation.more })
        : page.getByRole("navigation", { name: en.nav.mainNavigation });
      await expect(navigation.getByRole("link", { name: words.title, exact: true })).toHaveCount(0);
      await expect(navigation.getByRole("link", { name: en.books.title, exact: true })).toHaveCount(0);
      await navigation.getByRole("link", { name: en.books.accountant, exact: true }).click();
      await expect(page.getByRole("heading", { name: en.books.accountant, level: 1 })).toBeVisible();
      const workspace = page.getByRole("navigation", { name: en.books.workspace });
      await expect(workspace.getByRole("link", { name: en.books.title })).toHaveAttribute("aria-current", "page");
      await workspace.getByRole("link", { name: words.title, exact: true }).click();
      await expect(workspace.getByRole("link", { name: words.title })).toHaveAttribute("aria-current", "page");
      await expect(page.getByRole("button", { name: en.navigation.moreSettings })).toHaveCount(0);
      await expect(page).toHaveURL(new RegExp(`/b/${owner.businessId}/settings/documents$`));
      await expect(page.getByText(words.notice)).toBeVisible();
      if (phone) {
        await page.getByRole("button", { name: en.palette.open, exact: true }).click();
        const palette = page.getByRole("dialog", { name: en.palette.title });
        await expect(palette).toBeVisible();
        await page.keyboard.type(en.books.accountant);
        await expect(palette.getByRole("option", { name: new RegExp(en.books.title) })).toBeVisible();
        await expect(palette.getByRole("option", { name: new RegExp(words.title) })).toBeVisible();
        await page.keyboard.press("Escape");
        await expect(palette).toBeHidden();
      }
      const intake = page.locator("section").filter({ has: page.getByRole("heading", { name: words.add, exact: true }) });
      const exceptions = page.locator("#document-exceptions");
      const history = page.getByRole("dialog", { name: words.more });
      const filed = page.locator("section").filter({ has: page.getByRole("heading", { name: words.list, exact: true }) });
      await intake.getByText(words.autoSettings, { exact: true }).click();
      const strict = intake.getByRole("checkbox", { name: words.strict, exact: true });
      await expect(strict).toBeChecked();
      await strict.click();
      await expect(strict).not.toBeChecked();
      await page.reload();
      await intake.getByText(words.autoSettings, { exact: true }).click();
      await expect(strict).not.toBeChecked();
      await strict.click();
      await expect(strict).toBeChecked();
      await upload(page, intake.getByRole("button", { name: words.upload }), unreadable);
      await expect(exceptions.getByText(words.failed)).toBeVisible();
      await upload(page, exceptions.getByRole("button", { name: words.betterPhoto }), disputed);
      const choice = exceptions.getByRole("button", { name: "$142.80", exact: true });
      await expect(choice).toBeVisible();
      const crop = exceptions.getByRole("img", { name: words.crop }).first();
      await expect(crop).toBeVisible();
      await expect.poll(() => crop.evaluate((image: HTMLImageElement) => image.naturalWidth)).toBeGreaterThan(0);
      expect(await seriousViolations(page)).toEqual([]);
      await choice.click();
      const replaced = filed.getByRole("listitem").filter({ hasText: words.states.superseded });
      await replaced.getByRole("button", { name: words.more }).click();
      expect((await download(page, history.getByRole("button", { name: words.original }))).data).toEqual(unreadable);
      await history.getByRole("button", { name: en.common.close, exact: true }).first().click();
      const verified = filed.getByRole("listitem").filter({ hasText: words.states.reviewed });
      await expect(verified).toContainText("$142.80");
      await verified.getByRole("button", { name: words.more }).click();
      await history.getByText(words.history, { exact: true }).click();
      await expect(history.getByText(words.events.answered, { exact: true })).toBeVisible();
      const original = await download(page, history.getByRole("button", { name: words.original }));
      expect(original.data).toEqual(disputed);
      // Optional owner correction is still accessible and keeps undisputed fields.
      await history.getByText(words.review, { exact: true }).click();
      await history.getByLabel(words.vendor).fill("Synthetic supplier");
      await history.getByRole("button", { name: words.confirm }).click();
      await expect(history).toBeHidden();
      await expect(verified).toContainText("Synthetic supplier");
      await expect(verified).toContainText("$142.80");

      await upload(page, intake.getByRole("button", { name: words.upload }), agreeing);
      const automatic = filed.getByRole("listitem").filter({ hasText: words.states.auto_accepted });
      await expect(automatic).toBeVisible();
      await automatic.getByRole("button", { name: words.undo }).click();
      await expect(exceptions.getByText(words.states.needs_one_answer)).toBeVisible();
      await exceptions.getByRole("button", { name: "$52.10", exact: true }).click();
      await expect(filed.getByRole("listitem").filter({ hasText: "$52.10" }).filter({ hasText: words.states.reviewed })).toBeVisible();
      await expect(exceptions.getByText(words.states.needs_one_answer)).toHaveCount(0);

      await page.getByLabel(words.month, { exact: true }).fill("2026-01");
      const zip = await download(page, page.getByRole("button", { name: words.monthEnd }));
      expect(zip.name).toMatch(/2026-01\.zip$/);
      expect(zip.data.includes(Buffer.from("documents.csv"))).toBeTruthy();

      await verified.filter({ hasText: "Synthetic supplier" }).getByRole("button", { name: words.more }).click();
      await history.getByRole("button", { name: words.remove }).click();
      const confirmation = page.getByRole("dialog", { name: words.remove, exact: true });
      await confirmation.getByRole("button", { name: words.remove }).click();
      await expect(page.getByText("Synthetic supplier", { exact: true })).toHaveCount(0);

      await upload(page, intake.getByRole("button", { name: words.upload }), unavailable);
      await expect(exceptions.getByText(words.serviceUnavailable)).toBeVisible();
      await expect(exceptions.getByText(words.failed)).toHaveCount(0);
      const retried = page.waitForResponse((response) =>
        response.request().method() === "POST" && response.url().endsWith("/retry"));
      await exceptions.getByRole("button", { name: words.retry, exact: true }).click();
      const response = await retried;
      expect(response.ok()).toBe(true);
      const result = await response.json();
      expect(result).toMatchObject({ state: "extraction_unavailable", can_retry: true });
      expect(response.url()).toContain(`/documents/${result.id}/retry`);
      await page.reload();
      await exceptions.getByRole("button", { name: words.more, exact: true }).click();
      await history.getByText(words.history, { exact: true }).click();
      await expect(history.getByText(words.events.retry_started, { exact: true })).toBeVisible();
      expect((await download(page, history.getByRole("button", { name: words.original }))).data).toEqual(unavailable);
      await history.getByRole("button", { name: en.common.close, exact: true }).first().click();
      await expect(history).toBeHidden();
      await cashBookJourney(page);
    } finally {
      const reset = await request.put(flag, { headers: apiHeaders, data: {
        is_enabled: false, rollout_percent: 0, included_business_ids: [], excluded_business_ids: [], reason: "Offline documents complete",
      } });
      expect(reset.status()).toBe(200);
    }
  });
}
