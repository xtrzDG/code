"use client";

import { formatLocalDate } from "@/components/insights/dates";
import { BarFill } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";
import { formatNumber } from "@/lib/format";
import { firstDayOfWeek } from "@/lib/intl/localeCalendar";

import { monthCells } from "../_lib/calendarDates";
import type { CalendarGrid } from "../_lib/calendarTypes";
import { dayLoad } from "../_lib/weekLoad";
import { CLOSED_HATCH } from "../calendarStyles";

/** Dots drawn for a day's bookings at most (the count says how many). */
const MAX_DOTS = 4;

/**
 * The month (Bookings → Month): its days a week to a row, each with how
 * many bookings (a dot each, up to four) and how full the day is; a day
 * with nothing open is hatched. A day opens by place (Day). The counts
 * come without the bookings (GET …/bookings/grid?include_bookings=false).
 */
export function MonthView({
  grid,
  anchor,
  today,
  onOpenDay,
}: {
  grid: CalendarGrid;
  anchor: string;
  today: string;
  onOpenDay: (date: string) => void;
}) {
  const { t, tp, locale } = useI18n();
  const firstDay = firstDayOfWeek(locale);
  const rows = monthCells(anchor, firstDay);
  const byDate = new Map(grid.days.map((day) => [day.date, day]));
  const weekdays = (rows[0] ?? []).map((_, index) => {
    // 2024-01-01 was a Monday: the weekday names from the locale's first day.
    const date = `2024-01-${String(((firstDay - 1 + index) % 7) + 1).padStart(2, "0")}`;
    return { short: formatLocalDate(date, locale, { weekday: "short" }), long: formatLocalDate(date, locale, { weekday: "long" }) };
  });

  return (
    <div className="overflow-x-auto rounded-2xl border border-line bg-surface p-2">
      <table
        aria-label={t("bookingCalendar.month.label", { month: formatLocalDate(anchor, locale, { month: "long", year: "numeric" }) })}
        className="w-full min-w-[20rem] table-fixed border-separate border-spacing-1"
      >
        <thead>
          <tr>
            {weekdays.map((weekday) => (
              <th key={weekday.long} scope="col" abbr={weekday.long} className="px-1 py-1 text-[11px] font-medium tracking-wide text-ink-subtle uppercase">
                {weekday.short}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.find(Boolean) ?? "empty"}>
              {row.map((date, index) => {
                if (date === null) {
                  return <td key={`blank-${index}`} aria-hidden className="rounded-lg bg-surface-muted/50" />;
                }
                const day = byDate.get(date);
                const load = day ? dayLoad(day) : { share: null, count: 0 };
                const isClosed = load.share === null && load.count === 0;
                const isToday = date === today;
                const percent = formatNumber(load.share ?? 0, locale, { style: "percent", maximumFractionDigits: 0 });
                // Said after what the cell shows (its number and count), so its name holds its visible words.
                const more = [
                  formatLocalDate(date, locale, { weekday: "long", day: "numeric", month: "long" }),
                  ...(isClosed ? [t("bookingCalendar.week.closed")] : []),
                  ...(load.share !== null && load.count > 0 ? [t("bookingCalendar.week.share", { percent })] : []),
                ].join(", ");
                return (
                  <td key={date} className="p-0 align-top">
                    <button
                      type="button"
                      onClick={() => onOpenDay(date)}
                      aria-current={isToday ? "date" : undefined}
                      data-calendar-month-day={date}
                      className={cn(
                        "flex h-20 w-full cursor-pointer flex-col items-start gap-1 rounded-lg border border-line p-1.5 text-start transition-colors hover:border-line-strong sm:h-24 sm:p-2",
                        isClosed ? cn("bg-surface-muted", CLOSED_HATCH) : "bg-surface",
                        isToday && "border-accent-solid ring-1 ring-accent-solid",
                      )}
                    >
                      <span
                        className={cn(
                          "grid size-6 place-items-center rounded-full text-xs font-semibold tabular-nums",
                          isToday ? "bg-accent-solid text-on-accent" : "text-ink",
                        )}
                      >
                        {formatLocalDate(date, locale, { day: "numeric" })}
                      </span>
                      {load.count > 0 ? (
                        <span aria-hidden className="flex flex-wrap items-center gap-0.5">
                          {Array.from({ length: Math.min(load.count, MAX_DOTS) }, (_, dot) => (
                            <span key={dot} className="size-1.5 rounded-full bg-accent-solid" />
                          ))}
                        </span>
                      ) : null}{" "}
                      {load.count > 0 ? (
                        <span className="mt-auto text-[11px] text-ink-muted tabular-nums max-sm:sr-only">{tp("bookings.count", load.count)}</span>
                      ) : null}
                      <span className="sr-only">{`, ${more}`}</span>
                      {load.share !== null && load.count > 0 ? (
                        <span aria-hidden className="h-1 w-full overflow-hidden rounded-full bg-surface-muted max-sm:mt-auto">
                          <BarFill percent={Math.round(load.share * 100)} className="h-full rounded-full bg-accent-solid" />
                        </span>
                      ) : null}
                    </button>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
