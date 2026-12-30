"use client";

import { useI18n } from "@/i18n/client";
import { formatDate, formatDateTime, formatMoney, formatNumber } from "@/lib/format";

/** Numbers, money and UTC times of the Outreach page in the interface language. */
export function useOutreachFormat() {
  const { locale } = useI18n();
  return {
    number: (value: number) => formatNumber(value, locale),
    money: (money: { amount_minor: number; currency_code: string }) => formatMoney(money.amount_minor, money.currency_code, locale),
    dateTime: (micros: number) => formatDateTime(micros, { locale, timeZone: "UTC", dateStyle: "short" }),
    date: (micros: number) => formatDate(micros, { locale, timeZone: "UTC", dateStyle: "medium" }),
  };
}

export type OutreachFormat = ReturnType<typeof useOutreachFormat>;
