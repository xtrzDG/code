import type { ReasonMessages } from "@/api/errors";
import { CALENDAR_REFUSAL_MESSAGES } from "@/components/bookings/calendarRefusals";

/** Why the API refused a deposit change (`reasons[].code`, DepositRefusalCode), in words. */
export const DEPOSIT_REFUSAL_MESSAGES: ReasonMessages = {
  ...CALENDAR_REFUSAL_MESSAGES,
  link_not_https: () => ({ key: "deposits.pages.refusals.linkNotHttps" }),
  link_invalid: () => ({ key: "deposits.pages.refusals.linkInvalid" }),
  template_invalid: () => ({ key: "deposits.pages.refusals.templateInvalid" }),
  no_payment_link: () => ({ key: "deposits.pages.refusals.noPaymentLink" }),
  currency_mismatch: () => ({ key: "deposits.pages.refusals.currencyMismatch" }),
  status_changed: () => ({ key: "deposits.pages.refusals.statusChanged" }),
};
