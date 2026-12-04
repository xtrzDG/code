"use client";

import { useId } from "react";

import { useBookableOffers } from "@/api/offers";
import { useLocalNow } from "@/app/b/[businessId]/bookings/_lib/useLocalNow";
import { useBusiness } from "@/components/business/BusinessContext";
import { RefreshFailed } from "@/components/insights/common";
import { addDays } from "@/components/insights/dates";
import type { BookingView } from "@/components/insights/types";
import { Alert, Card, ErrorState, LoadingRegion, Skeleton } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { firstDayOfWeek } from "@/lib/intl/localeCalendar";

import { bookingTone } from "./_lib/bookingColours";
import { calendarWindow, shiftAnchor } from "./_lib/calendarDates";
import { dayViewOf, filledGrid, withCancelled, type CalendarDraft, type CalendarGrid, type CalendarOptions, type CalendarView } from "./_lib/calendarTypes";
import { nowMinuteOn } from "./_lib/timeGrid";
import type { CalendarDisplay } from "./CalendarLegend";
import { CalendarToolbar } from "./CalendarToolbar";
import { DayView } from "./day/DayView";
import { MonthView } from "./month/MonthView";
import { MoveMessageOffer } from "./MoveMessageOffer";
import { NightsView } from "./nights/NightsView";
import { useBookingGrid } from "./useBookingGrid";
import { useCalendarMove } from "./useCalendarMove";
import { useCancelledBookings } from "./useCancelledBookings";
import { WeekGrid } from "./week/WeekGrid";
import { WeekHeatmap } from "./week/WeekHeatmap";

/** A change of what the calendar shows, kept in the page's address. */
export interface CalendarChange {
  view?: CalendarView;
  anchor?: string;
  includeTest?: boolean;
  options?: Partial<CalendarOptions>;
}

/**
 * The bookings calendar (Bookings → Day, Week, Month, Occupancy, Nights)
 * in the business time zone: the toolbar's dates, then one day by place,
 * the week by the hour, the month's counts, the week's occupancy heatmap
 * or the rooms by night, loaded in one call per window (GET
 * …/bookings/grid; the month and the heatmap read the load alone), with
 * the cancelled bookings of the window when asked for. The previous window
 * stays, dimmed, while the next one loads. After a move, the message about
 * the new time for the customer is offered above the grid.
 */
export function BookingCalendar({
  view,
  anchor,
  includeTest,
  options,
  onNavigate,
  onOpen,
  onCreate,
}: {
  view: CalendarView;
  anchor: string;
  includeTest: boolean;
  options: CalendarOptions;
  onNavigate: (change: CalendarChange) => void;
  onOpen: (booking: BookingView) => void;
  onCreate: (draft: CalendarDraft) => void;
}) {
  const { t, locale } = useI18n();
  const { business } = useBusiness();
  const now = useLocalNow(business.timezone);
  const today = now.slice(0, 10);
  const window = calendarWindow(view, anchor, firstDayOfWeek(locale));
  const isTimeGrid = view === "day" || view === "week";
  const grid = useBookingGrid(window, { includeTest, withBookings: view !== "occupancy" && view !== "month" });
  const cancelled = useCancelledBookings(window, { includeTest, enabled: isTimeGrid && options.showCancelled });
  const offerIds = (useBookableOffers(business.id, { enabled: isTimeGrid }).data ?? []).map((offer) => offer.id);
  const { move, message, dismissMessage } = useCalendarMove();
  const headingId = useId();
  const filled = grid.data ? filledGrid(grid.data) : undefined;
  const data: CalendarGrid | undefined =
    filled && isTimeGrid && options.showCancelled ? { ...filled, bookings: withCancelled(filled.bookings, cancelled.data?.items ?? []) } : filled;
  const display: CalendarDisplay = {
    colour: options.colour,
    offerIds,
    showCancelled: options.showCancelled,
    toneOf: (booking) => bookingTone(booking, options.colour, offerIds),
  };
  // A day opens by place and hour, or by night where every place is a room (a guest house has no Day).
  const openDay = (date: string) => onNavigate({ view: data ? dayViewOf(data.places) : "day", anchor: date });

  return (
    <section aria-labelledby={headingId} className="space-y-4">
      <CalendarToolbar
        headingId={headingId}
        view={view}
        anchor={anchor}
        window={{ from: window.from, to: addDays(window.from, window.days - 1) }}
        today={today}
        includeTest={includeTest}
        options={options}
        onAnchor={(date) => onNavigate({ anchor: date })}
        onIncludeTest={(include) => onNavigate({ includeTest: include })}
        onOptions={(change) => onNavigate({ options: change })}
      />
      {grid.error && data ? <RefreshFailed error={grid.error} onRetry={grid.reload} /> : null}
      {data?.is_truncated ? <Alert tone="warning">{t("bookingCalendar.truncated")}</Alert> : null}
      <MoveMessageOffer message={message} onDismiss={dismissMessage} />
      {data === undefined ? (
        grid.error ? (
          <Card>
            <ErrorState error={grid.error} onRetry={grid.reload} />
          </Card>
        ) : (
          <LoadingRegion label={t("bookingCalendar.loading")}>
            <Skeleton className="h-[28rem] w-full rounded-2xl" />
          </LoadingRegion>
        )
      ) : (
        <div className={grid.isPlaceholder ? "animate-settle opacity-60 transition-opacity" : "animate-settle transition-opacity"} aria-busy={grid.isPlaceholder || undefined}>
          {view === "day" ? (
            <DayView
              grid={data}
              date={anchor}
              nowMinute={nowMinuteOn(now, anchor)}
              display={display}
              onOpen={onOpen}
              onCreate={onCreate}
              onMove={move}
              onShift={(step) => onNavigate({ anchor: shiftAnchor("day", anchor, step) })}
            />
          ) : view === "week" ? (
            <WeekGrid grid={data} localNow={now} display={display} onOpen={onOpen} onCreate={onCreate} onMove={move} onOpenDay={openDay} />
          ) : view === "month" ? (
            <MonthView grid={data} anchor={anchor} today={today} onOpenDay={openDay} />
          ) : view === "nights" ? (
            <NightsView grid={data} today={today} onOpen={onOpen} onCreate={onCreate} onMove={move} />
          ) : (
            <WeekHeatmap grid={data} today={today} onOpenDay={(date, next) => onNavigate({ view: next, anchor: date })} />
          )}
        </div>
      )}
    </section>
  );
}
