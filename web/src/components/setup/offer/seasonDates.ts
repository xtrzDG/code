import type { Schema } from "@/api/types";
import { formatLocalDate } from "@/components/insights/dates";

/** Recurring dates have no year. The anchor also admits February 29. */
export function seasonDates(rate: Schema<"SeasonalNightlyRate">, locale: string) {
  const day = (value: string) => formatLocalDate(`2000-${value}`, locale, { month: "short", day: "numeric" });
  return `${day(rate.starts_on)} – ${day(rate.ends_on)}`;
}
