"use client";

import { BOOKING_STATUS } from "@/components/insights/labels";
import type { BookingStatus, BookingView } from "@/components/insights/types";
import { UserContent } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { useClientStyle } from "@/lib/csp/clientStyle";
import { cn } from "@/lib/cn";

import { serviceLegend, STATUS_TONES, toneStyle } from "./_lib/bookingColours";
import type { ColourMode } from "./_lib/calendarTypes";
import { TONE_MARK } from "./day/BookingBlock";

/** How the time grids colour bookings: the mode, the business's offers in order, and whether cancelled ones show. */
export interface CalendarDisplay {
  colour: ColourMode;
  offerIds: readonly string[];
  showCancelled: boolean;
  toneOf: (booking: BookingView) => string;
}

/** The nights' colours: by status only. */
export const STATUS_DISPLAY: CalendarDisplay = { colour: "status", offerIds: [], showCancelled: false, toneOf: (booking) => STATUS_TONES[booking.status] };

/** The statuses of the legend (a booking held for its deposit waits like a request). */
const LEGEND_STATUSES: readonly BookingStatus[] = ["pending", "confirmed", "completed", "no_show"];

function Dot({ tone, faded = false }: { tone: string; faded?: boolean }) {
  // The tone is a style attribute: only after hydration (the CSP refuses it in the server's HTML).
  const style = useClientStyle(toneStyle(tone));
  return <span aria-hidden style={style} className={cn("size-2.5 shrink-0 rounded-full", TONE_MARK, faded && "opacity-55")} />;
}

/**
 * What the colours of the bookings mean (their statuses, or the services
 * shown), and how to move one.
 */
export function CalendarLegend({
  hintId,
  showHint,
  hint,
  display,
  bookings,
}: {
  hintId: string;
  showHint: boolean;
  /** How to move a booking on this view (the week keeps its place); the day's by default. */
  hint?: string;
  display: CalendarDisplay;
  bookings: readonly BookingView[];
}) {
  const { t } = useI18n();
  const statuses: readonly BookingStatus[] = display.showCancelled ? [...LEGEND_STATUSES, "cancelled"] : LEGEND_STATUSES;
  return (
    <div className="flex flex-wrap items-start justify-between gap-x-6 gap-y-2 text-xs text-ink-muted">
      {display.colour === "service" ? (
        <ul aria-label={t("bookingCalendar.legendServices")} className="flex flex-wrap items-center gap-x-4 gap-y-1.5">
          {serviceLegend(bookings, display.offerIds).map((entry) => (
            <li key={entry.key} className="flex items-center gap-1.5">
              <Dot tone={entry.tone} />
              {entry.title ? <UserContent>{entry.title}</UserContent> : t("bookingCalendar.noService")}
            </li>
          ))}
        </ul>
      ) : (
        <ul aria-label={t("bookingCalendar.legend")} className="flex flex-wrap items-center gap-x-4 gap-y-1.5">
          {statuses.map((status) => (
            <li key={status} className="flex items-center gap-1.5">
              <Dot tone={STATUS_TONES[status]} faded={status === "cancelled"} />
              <span className={status === "cancelled" ? "line-through" : undefined}>{t(BOOKING_STATUS[status].label)}</span>
            </li>
          ))}
        </ul>
      )}
      <p id={hintId} className={cn("max-w-prose text-ink-subtle", !showHint && "sr-only")}>
        {hint ?? t("bookingCalendar.moveHint")}
      </p>
    </div>
  );
}
