"use client";

import { IconChevronRight } from "@/components/icons";
import { formatLocalDate, isLocalDate } from "@/components/insights/dates";
import { SegmentedControl } from "@/components/insights/SegmentedControl";
import { buttonClasses, Checkbox, DateField } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";

import { formatDateSpan, shiftAnchor } from "./_lib/calendarDates";
import type { CalendarOptions, CalendarView, ColourMode } from "./_lib/calendarTypes";

const ARROW = cn(buttonClasses({ variant: "secondary", size: "sm" }), "w-8 justify-center px-0");

/** The heading of what is shown: the day, the month, or the window's first and last dates. */
function useHeading(view: CalendarView, anchor: string, window: { from: string; to: string }): string {
  const { locale } = useI18n();
  if (view === "day") {
    return formatLocalDate(anchor, locale, { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  }
  return view === "month" ? formatLocalDate(anchor, locale, { month: "long", year: "numeric" }) : formatDateSpan(window.from, window.to, locale);
}

/**
 * The calendar's dates: back and on (a day, a week or a month), Today, the
 * date picker (the cabinet's DateField), what is shown as a heading, and
 * the test bookings switch; on the time grids also what the colours say
 * (status or service) and whether cancelled bookings show.
 */
export function CalendarToolbar({
  headingId,
  view,
  anchor,
  window,
  today,
  includeTest,
  options,
  onAnchor,
  onIncludeTest,
  onOptions,
}: {
  headingId: string;
  view: CalendarView;
  anchor: string;
  window: { from: string; to: string };
  today: string;
  includeTest: boolean;
  options: CalendarOptions;
  onAnchor: (date: string) => void;
  onIncludeTest: (include: boolean) => void;
  onOptions: (change: Partial<CalendarOptions>) => void;
}) {
  const { t } = useI18n();
  const showsToday = window.from <= today && today <= window.to;
  const isTimeGrid = view === "day" || view === "week";
  const heading = useHeading(view, anchor, window);
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
        <div role="group" aria-label={t("bookingCalendar.toolbar.label")} className="flex items-center gap-1">
          <button type="button" className={ARROW} aria-label={t(`bookingCalendar.toolbar.previous.${view}`)} onClick={() => onAnchor(shiftAnchor(view, anchor, -1))}>
            <IconChevronRight className="size-4 rotate-180 rtl:rotate-0" aria-hidden />
          </button>
          <button
            type="button"
            className={buttonClasses({ variant: "secondary", size: "sm" })}
            disabled={showsToday}
            onClick={() => onAnchor(today)}
          >
            {t("bookingCalendar.toolbar.today")}
          </button>
          <button type="button" className={ARROW} aria-label={t(`bookingCalendar.toolbar.next.${view}`)} onClick={() => onAnchor(shiftAnchor(view, anchor, 1))}>
            <IconChevronRight className="size-4 rtl:rotate-180" aria-hidden />
          </button>
        </div>
        <h2 id={headingId} className="min-w-0 text-base font-semibold text-ink first-letter:uppercase">
          {heading}
        </h2>
        <div className="flex w-full flex-wrap items-center gap-x-4 gap-y-2 sm:ms-auto sm:w-auto">
          <DateField
            aria-label={t("bookingCalendar.toolbar.date")}
            value={anchor}
            today={today}
            onChange={(value) => {
              if (isLocalDate(value)) {
                onAnchor(value);
              }
            }}
            className="w-44"
          />
          <Checkbox
            label={t("bookingCalendar.toolbar.includeTest")}
            checked={includeTest}
            onChange={(event) => onIncludeTest(event.target.checked)}
            className="items-center"
          />
        </div>
      </div>
      {isTimeGrid ? (
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <SegmentedControl<ColourMode>
            label={t("bookingCalendar.toolbar.colour")}
            value={options.colour}
            onChange={(colour) => onOptions({ colour })}
            options={[
              { value: "status", label: t("bookingCalendar.toolbar.byStatus") },
              { value: "service", label: t("bookingCalendar.toolbar.byService") },
            ]}
          />
          <Checkbox
            label={t("bookingCalendar.toolbar.showCancelled")}
            checked={options.showCancelled}
            onChange={(event) => onOptions({ showCancelled: event.target.checked })}
            className="items-center"
          />
        </div>
      ) : null}
    </div>
  );
}
