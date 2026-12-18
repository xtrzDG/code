/** `growthValue.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { growthValueEn } from "./growthValue.en";

export const growthValueRu: Translation<typeof growthValueEn> = {
  label: "Записи, которые вернул помощник",
  waitlist: {
    one: "{count} из листа ожидания",
    few: "{count} из листа ожидания",
    many: "{count} из листа ожидания",
    other: "{count} из листа ожидания",
  },
  campaign: {
    one: "{count} по сообщению о повторном визите",
    few: "{count} по сообщениям о повторном визите",
    many: "{count} по сообщениям о повторном визите",
    other: "{count} по сообщениям о повторном визите",
  },
  worth: "≈ {money}",
  waitlistHint: "Освободившиеся места заняли клиенты из листа ожидания.",
  campaignHint: "Клиенты, которые снова записались после сообщения.",
  rows: {
    waitlistBookings: "Записи из листа ожидания",
    waitlistValue: "Сумма записей из листа ожидания",
    campaignBookings: "Записи по сообщениям о повторном визите",
    campaignValue: "Сумма записей по сообщениям о повторном визите",
  },
};
