import { act, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { queryCache } from "@/api/queryCache";
import type { CountryListItem, CurrentUserView } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { answerGet, failure, ok, pending } from "@/test/fakeApi";
import { renderInLocale, textsIn } from "@/test/render";

import { business } from "../../../../settings/_lib/settingsFixtures";
import type { PhoneLineView, PhoneNumberOffers } from "../../_lib/phoneLine";
import { AUSTIN, RENTED } from "./phoneNumberFixtures";
import { PhoneNumberPanel } from "./PhoneNumberPanel";

vi.mock("@/api/client", () => ({ api: { GET: vi.fn(), POST: vi.fn(), PUT: vi.fn(), DELETE: vi.fn() } }));

const LINE_PATH = "/v1/businesses/{business_id}/phone-line";
const OFFERS_PATH = "/v1/businesses/{business_id}/phone-line/offers";
const me = { user: { id: "user_owner", is_platform_admin: false } } as unknown as CurrentUserView;
const EMPTY_LINE: PhoneLineView = {
  business_id: business.id,
  are_numbers_self_serve: true,
  self_serve_countries: ["US"],
  default_country_code: "US",
};
const COUNTRIES = {
  display_language: "en",
  countries: [
    { country_code: "GE", display_name: "Georgia", english_name: "Georgia", calling_code: 995, onboarding_status: "supported" },
    { country_code: "US", display_name: "United States", english_name: "United States", calling_code: 1, onboarding_status: "supported" },
  ] as CountryListItem[],
};

function answer(line: PhoneLineView, offers: PhoneNumberOffers = AUSTIN) {
  answerGet((path) => {
    if (path === LINE_PATH) return ok(line);
    if (path === OFFERS_PATH) return ok(offers);
    if (path === "/v1/catalog/countries") return ok(COUNTRIES);
    return pending();
  });
}

function renderPanel(canManage = true, onChanged = vi.fn(), profile = business) {
  renderInLocale(
    <BusinessProvider business={profile} me={me}>
      <PhoneNumberPanel canManage={canManage} onChanged={onChanged} />
    </BusinessProvider>,
  );
  return onChanged;
}

describe("the phone card's number from us", () => {
  const { t } = textsIn("en");

  beforeEach(() => {
    queryCache.clear();
    vi.mocked(api.GET).mockReset();
    vi.mocked(api.POST).mockReset();
    vi.mocked(api.DELETE).mockReset();
  });

  it("looks up the business city only after opening and never chooses a number", async () => {
    answer(EMPTY_LINE);
    renderPanel(true, vi.fn(), { ...business, country_code: "US", city: " Austin " });
    const user = userEvent.setup();
    const open = await screen.findByText(t("phoneNumbers.panel.getNumber"));
    const searches = () => (vi.mocked(api.GET).mock.calls as unknown[][]).filter(([path]) => path === OFFERS_PATH);
    expect(searches()).toHaveLength(0);
    await user.click(open);
    const dialog = within(await screen.findByRole("dialog"));
    expect(await dialog.findByText("+1 512-555-0142")).toBeTruthy();
    expect(searches()).toHaveLength(1);
    expect(searches()[0]?.[1]).toMatchObject({ params: { query: { country: "US", city: "Austin" } } });
    await user.selectOptions(dialog.getByLabelText(t("phoneNumbers.dialog.country")), "GE");
    expect((dialog.getByLabelText(t("phoneNumbers.dialog.city"), { exact: false }) as HTMLInputElement).value).toBe("");
    expect(dialog.queryByText("+1 512-555-0142")).toBeNull();
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("drops a late local suggestion when the owner has edited the city", async () => {
    let resolve!: (value: unknown) => void;
    const late = new Promise((done) => { resolve = done; });
    answerGet((path) => {
      if (path === LINE_PATH) return ok(EMPTY_LINE);
      if (path === OFFERS_PATH) return late;
      return pending();
    });
    renderPanel(true, vi.fn(), { ...business, country_code: "US", city: "Austin" });
    const user = userEvent.setup();
    await user.click(await screen.findByText(t("phoneNumbers.panel.getNumber")));
    const dialog = within(await screen.findByRole("dialog"));
    const city = dialog.getByLabelText(t("phoneNumbers.dialog.city"), { exact: false });
    expect((city as HTMLInputElement).value).toBe("Austin");
    await user.clear(city);
    await act(async () => resolve(await ok(AUSTIN)));
    expect(dialog.queryByText("+1 512-555-0142")).toBeNull();
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("finds numbers near the city written and shows their monthly price", async () => {
    answer(EMPTY_LINE);
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByText(t("phoneNumbers.panel.getNumber")));
    const dialog = await screen.findByRole("dialog");
    await user.click(within(dialog).getByLabelText(t("phoneNumbers.dialog.city"), { exact: false }));
    await user.paste("Austin");
    await user.click(within(dialog).getByText(t("phoneNumbers.dialog.search")));

    expect(await within(dialog).findByText("+1 512-555-0142")).toBeTruthy();
    expect(within(dialog).getByText(/a month for any of them/)).toBeTruthy();
    const offersCall = (vi.mocked(api.GET).mock.calls as unknown[][]).find(([path]) => path === OFFERS_PATH);
    const query = offersCall?.[1] as { params: { query: Record<string, string> } };
    expect(query.params.query).toMatchObject({ country: "US", number_type: "local", city: "Austin" });
  });

  it("takes a number after confirming, at the price the owner saw", async () => {
    answer(EMPTY_LINE);
    vi.mocked(api.POST).mockImplementation((() => ok(RENTED)) as never);
    const onChanged = renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByText(t("phoneNumbers.panel.getNumber")));
    const dialog = await screen.findByRole("dialog");
    await user.click(within(dialog).getByText(t("phoneNumbers.dialog.search")));
    await user.click(await within(dialog).findByRole("button", { name: t("phoneNumbers.offers.takeLabel", { number: "+1 512-555-0142" }) }));
    // The confirmation says the number takes calls only (no text sent to it is read).
    expect(within(dialog).getByText(t("phoneNumbers.confirm.callsOnly"))).toBeTruthy();
    await user.click(within(dialog).getByRole("button", { name: t("phoneNumbers.confirm.take") }));

    const [path, init] = vi.mocked(api.POST).mock.calls[0]! as [string, { body: unknown }];
    expect(path).toBe("/v1/businesses/{business_id}/phone-line/number");
    expect(init.body).toEqual({
      phone_number: "+15125550142",
      number_type: "local",
      offer_token: "1767225600.AAAAAAAAAAAAAAAAAAAAAA",
      monthly_price: { amount_minor: 500, currency_code: "GEL" },
      locality: "Austin",
    });
    expect(onChanged).toHaveBeenCalledOnce();
  });

  it.each(["GE", "IT"])("uses the business country %s even outside the loaded catalogue or self-service list", async (country) => {
    answer({ ...EMPTY_LINE, default_country_code: country }, { country_code: country, number_type: "local", availability: "requires_documents" });
    vi.mocked(api.POST).mockImplementation((() =>
      ok({ country_code: country, number_type: "local", status: "open", requested_at: 1 })) as never);
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByText(t("phoneNumbers.panel.getNumber")));
    const dialog = await screen.findByRole("dialog");
    expect(within(dialog).getByRole<HTMLSelectElement>("combobox", { name: t("phoneNumbers.dialog.country") }).value).toBe(country);
    await user.click(within(dialog).getByText(t("phoneNumbers.dialog.search")));
    expect(await within(dialog).findByText(t("phoneNumbers.request.requires_documents"))).toBeTruthy();
    await user.click(within(dialog).getByRole("button", { name: t("phoneNumbers.request.ask") }));

    const [path, init] = vi.mocked(api.POST).mock.calls[0]! as [string, { body: unknown }];
    expect(path).toBe("/v1/businesses/{business_id}/phone-line/request");
    expect(init.body).toEqual({ country_code: country, number_type: "local" });
  });

  it("words a number someone else has just taken", async () => {
    answer(EMPTY_LINE);
    vi.mocked(api.POST).mockImplementation((() =>
      failure(409, {
        error: "conflict",
        message: "This number is no longer available.",
        reasons: [{ code: "number_taken", message: "Search again.", details: [] }],
      })) as never);
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByText(t("phoneNumbers.panel.getNumber")));
    const dialog = await screen.findByRole("dialog");
    await user.click(within(dialog).getByText(t("phoneNumbers.dialog.search")));
    await user.click(await within(dialog).findByRole("button", { name: t("phoneNumbers.offers.takeLabel", { number: "+1 512-555-0142" }) }));
    await user.click(within(dialog).getByRole("button", { name: t("phoneNumbers.confirm.take") }));

    expect(await within(dialog).findByText(t("phoneNumbers.refusals.numberTaken"))).toBeTruthy();
  });

  it("asks for a card when the trial has none", async () => {
    answer(EMPTY_LINE);
    vi.mocked(api.POST).mockImplementation((() =>
      failure(409, {
        error: "conflict",
        message: "Numbers are rented with a paid plan or a card on file.",
        reasons: [{ code: "payment_method_required", message: "Add a card in Billing.", details: [] }],
      })) as never);
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByText(t("phoneNumbers.panel.getNumber")));
    const dialog = await screen.findByRole("dialog");
    await user.click(within(dialog).getByText(t("phoneNumbers.dialog.search")));
    await user.click(await within(dialog).findByRole("button", { name: t("phoneNumbers.offers.takeLabel", { number: "+1 512-555-0142" }) }));
    await user.click(within(dialog).getByRole("button", { name: t("phoneNumbers.confirm.take") }));

    expect(await within(dialog).findByText(t("phoneNumbers.refusals.paymentMethodRequired"))).toBeTruthy();
  });

  it("shows the rented number, its price and that it answers", async () => {
    answer({ ...EMPTY_LINE, rented_number: RENTED });
    renderPanel();

    expect(await screen.findByText("+1 512-555-0142")).toBeTruthy();
    expect(screen.getByText(t("phoneNumbers.panel.answering"))).toBeTruthy();
    expect(screen.getByText(/a month/)).toBeTruthy();
    expect(screen.getByText(t("phoneNumbers.panel.callsOnly"))).toBeTruthy();
    expect(screen.queryByRole("button", { name: t("phoneNumbers.panel.getNumber") })).toBeNull();
  });

  it("enables answering on the existing number without starting a new rental", async () => {
    const off: PhoneLineView = { ...EMPTY_LINE, answer_action: "enable", rented_number: { ...RENTED, is_attached: false } };
    let line = off;
    answerGet((path) => path === LINE_PATH ? ok(line) : pending());
    vi.mocked(api.POST).mockImplementation((() => {
      line = { ...EMPTY_LINE, answer_action: null, rented_number: RENTED };
      return ok(line);
    }) as never);
    renderPanel();
    await userEvent.setup().click(await screen.findByRole("button", { name: t("phoneNumbers.panel.enableAnswering") }));
    expect(await screen.findByText(t("phoneNumbers.panel.answering"))).toBeTruthy();
    expect(api.POST).toHaveBeenCalledTimes(1);
    expect(api.POST).toHaveBeenCalledWith("/v1/businesses/{business_id}/phone-line/answer", expect.anything());
  });

  it("shows an open request and cancels it", async () => {
    answer({
      ...EMPTY_LINE,
      open_request: { country_code: "GE", number_type: "local", city: "Batumi", status: "open", requested_at: 1 },
    });
    vi.mocked(api.DELETE).mockImplementation((() => ok(undefined)) as never);
    renderPanel();
    const user = userEvent.setup();

    expect(await screen.findByText(/near Batumi/)).toBeTruthy();
    await user.click(screen.getByRole("button", { name: t("phoneNumbers.panel.cancelRequest") }));

    expect(vi.mocked(api.DELETE).mock.calls[0]?.[0]).toBe("/v1/businesses/{business_id}/phone-line/request");
  });

  it("names the business's country while the country list is still loading", async () => {
    answerGet((path) => (path === LINE_PATH ? ok({ ...EMPTY_LINE, default_country_code: "GE" }) : pending()));
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByText(t("phoneNumbers.panel.getNumber")));
    const dialog = await screen.findByRole("dialog");
    const country = within(dialog).getByLabelText(t("phoneNumbers.dialog.country"), { exact: false });

    expect((country as HTMLSelectElement).value).toBe("GE");
    expect(within(country).getByRole("option", { name: /Georgia/ })).toBeTruthy();
    expect(within(country).queryByRole("option", { name: "GE" })).toBeNull();
  });

  it("shows the card loading", async () => {
    answerGet(() => pending());
    renderPanel();
    expect(await screen.findByRole("status")).toBeTruthy();
    expect(screen.getByText(t("phoneNumbers.panel.loading"))).toBeTruthy();
  });

  it("offers a retry when the phone line cannot be loaded", async () => {
    let calls = 0;
    answerGet((path) => {
      if (path !== LINE_PATH) return pending();
      calls += 1;
      return calls === 1 ? failure(500, { error: "internal", message: "Down." }) : ok(EMPTY_LINE);
    });
    renderPanel();
    const user = userEvent.setup();

    await user.click(await screen.findByRole("button", { name: t("common.retry") }));

    expect(await screen.findByText(t("phoneNumbers.panel.getNumber"))).toBeTruthy();
  });

  it("tells staff only an owner takes a number", async () => {
    answer(EMPTY_LINE);
    renderPanel(false);

    expect(await screen.findByText(t("phoneNumbers.panel.ownerOnly"))).toBeTruthy();
    expect(screen.queryByRole("button", { name: t("phoneNumbers.panel.getNumber") })).toBeNull();
  });
});
