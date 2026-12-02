"use client";

import { formatLocalDate, formatLocalTime } from "@/components/insights/dates";
import { useI18n } from "@/i18n/client";

import type { MovePreview } from "./useMoveGestures";

/**
 * What a screen reader hears while a booking is moved with the keys: where
 * it would go (on the week, the day and time: its place stays), or that it
 * stayed.
 */
export function useMoveAnnouncement(preview: MovePreview | null, isCancelled: boolean, across: "places" | "days" = "places"): string {
  const { t, locale } = useI18n();
  if (preview?.source === "keys") {
    const { target } = preview;
    const date = formatLocalDate(target.date, locale, { weekday: "long", day: "numeric", month: "long" });
    if (target.time && across === "days") {
      return t("bookingCalendar.move.pendingDay", { date, time: formatLocalTime(target.time, locale) });
    }
    return target.time
      ? t("bookingCalendar.move.pending", { place: target.resourceName, time: formatLocalTime(target.time, locale) })
      : t("bookingCalendar.move.pendingStay", {
          place: target.resourceName,
          date: formatLocalDate(target.date, locale, { day: "numeric", month: "long" }),
        });
  }
  return isCancelled ? t("bookingCalendar.move.cancelled") : "";
}
