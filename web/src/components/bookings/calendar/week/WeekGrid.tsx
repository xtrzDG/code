"use client";

import { useEffect, useId, useRef } from "react";

import { formatLocalDate } from "@/components/insights/dates";
import type { BookingView } from "@/components/insights/types";
import { usePartyWording } from "@/components/insights/usePartyWording";
import { localeDirection } from "@/i18n/config";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";

import { formatDateSpan } from "../_lib/calendarDates";
import type { CalendarDraft, CalendarGrid, MoveTarget } from "../_lib/calendarTypes";
import { SLOT_MINUTES, timeAxis, type Span } from "../_lib/dayLayout";
import { columnEntries, nowMinuteOn, openUnion, stackColumn } from "../_lib/timeGrid";
import { CalendarLegend, type CalendarDisplay } from "../CalendarLegend";
import { ghostOn, TimeColumn, TimeGutter } from "../day/DayColumn";
import { MINUTE_HEIGHT, weekLocator } from "../day/dayLocate";
import { useMoveAnnouncement } from "../useMoveAnnouncement";
import { useMoveGestures } from "../useMoveGestures";

/**
 * The week by the hour (Bookings → Week): the days are columns and the
 * rows the hours anything is open (and any booking outside them), hours
 * nothing is open hatched. Every place's bookings of a day share its
 * column in their tone: side by side when they start within half an
 * hour of one another, a later start laid over them (stackColumn). Drag one to
 * another day or time (its place stays), or focus it and use the arrows
 * (a quarter of an hour, the day beside), Enter moves it; a click on free
 * space starts a new booking that day; a day's head opens it by place.
 */
export function WeekGrid({
  grid,
  localNow,
  display,
  onOpen,
  onCreate,
  onMove,
  onOpenDay,
}: {
  grid: CalendarGrid;
  /** The business's local time now ("YYYY-MM-DDTHH:MM"). */
  localNow: string;
  display: CalendarDisplay;
  onOpen: (booking: BookingView) => void;
  onCreate: (draft: CalendarDraft) => void;
  onMove: (booking: BookingView, target: MoveTarget) => Promise<boolean>;
  onOpenDay: (date: string) => void;
}) {
  const { t, tp, locale } = useI18n();
  const party = usePartyWording();
  const hintId = useId();
  const scrollRef = useRef<HTMLDivElement>(null);
  const timeSlots = new Set(grid.places.filter((place) => place.booking_unit === "time_slot").map((place) => place.id));
  const days = grid.days.map((day) => ({
    date: day.date,
    open: openUnion([...day.business_ranges, ...day.places.filter((item) => timeSlots.has(item.resource_id)).flatMap((item) => item.open_ranges ?? [])]),
    entries: columnEntries(grid.bookings, day.date, (booking) => timeSlots.has(booking.resource_id)),
  }));
  const allEntries = days.flatMap((day) => day.entries);
  const axis: Span = timeAxis(
    days.flatMap((day) => day.open.map((span) => ({ opens_at: span.start, closes_at: span.end }))),
    allEntries.map((entry) => entry.span),
  );
  const gestures = useMoveGestures({
    onMove,
    places: [],
    bounds: { firstMinute: axis.start, lastMinute: axis.end - SLOT_MINUTES, firstDate: grid.date_from, lastDate: grid.date_to },
    forwardKey: localeDirection(locale) === "rtl" ? "ArrowLeft" : "ArrowRight",
    scroller: () => scrollRef.current,
    across: "days",
  });
  const announcement = useMoveAnnouncement(gestures.preview, gestures.isCancelled, "days");
  const today = localNow.slice(0, 10);
  const nowRef = useRef(nowMinuteOn(localNow, today));

  // The week opens at its first hour; with today in it, a little above now.
  useEffect(() => {
    const element = scrollRef.current;
    const now = grid.date_from <= today && today <= grid.date_to ? nowRef.current : null;
    if (element) {
      element.scrollTop = now === null ? 0 : Math.max((now - axis.start) * MINUTE_HEIGHT - element.clientHeight / 3, 0);
    }
  }, [grid.date_from, grid.date_to, today, axis.start]);

  const container = () => scrollRef.current;
  return (
    <div className="space-y-3">
      <div
        ref={scrollRef}
        role="region"
        tabIndex={-1}
        aria-label={t("bookingCalendar.weekGrid.label", { range: formatDateSpan(grid.date_from, grid.date_to, locale) })}
        data-calendar-week={grid.date_from}
        className="relative max-h-[min(70vh,46rem)] overflow-auto overscroll-contain rounded-2xl border border-line bg-surface max-lg:max-h-[calc(100dvh-15rem)]"
      >
        <div className="grid w-full min-w-[46rem] grid-cols-[3.5rem_repeat(7,minmax(6rem,1fr))]">
          <div className="sticky start-0 top-0 z-40 border-e border-b border-line bg-surface" />
          {days.map((day) => {
            const count = day.entries.filter((entry) => entry.item.status !== "cancelled").length;
            const isToday = day.date === today;
            return (
              <button
                key={day.date}
                type="button"
                onClick={() => onOpenDay(day.date)}
                title={t("bookingCalendar.weekGrid.openDay", {
                  date: formatLocalDate(day.date, locale, { weekday: "long", day: "numeric", month: "long" }),
                })}
                data-calendar-week-day={day.date}
                className={cn(
                  "sticky top-0 z-30 flex cursor-pointer flex-col items-center border-e border-b border-line bg-surface px-1 py-1.5 transition-colors last:border-e-0 hover:bg-surface-muted",
                )}
              >
                <span className={cn("text-[10px] font-medium tracking-wide uppercase", isToday ? "text-accent" : "text-ink-subtle")}>
                  {formatLocalDate(day.date, locale, { weekday: "short" })}
                </span>
                <span
                  className={cn(
                    "grid size-7 place-items-center rounded-full text-sm font-semibold tabular-nums",
                    isToday ? "bg-accent-solid text-on-accent" : "text-ink",
                  )}
                >
                  {formatLocalDate(day.date, locale, { day: "numeric" })}
                </span>
                <span className="text-[11px] text-ink-subtle tabular-nums">{tp("bookings.count", count)}</span>
              </button>
            );
          })}
          <TimeGutter axis={axis} />
          {days.map((day) => (
            <TimeColumn
              key={day.date}
              attributes={{ "data-calendar-date": day.date }}
              date={day.date}
              axis={axis}
              openRanges={day.open.map((span) => ({ opens_at: span.start, closes_at: span.end }))}
              laned={stackColumn(day.entries, true)}
              ghost={ghostOn(gestures.preview, (target) => target.date === day.date)}
              movingId={gestures.preview?.booking.id ?? null}
              nowMinute={nowMinuteOn(localNow, day.date)}
              hintId={hintId}
              party={party}
              toneOf={display.toneOf}
              onOpen={onOpen}
              onCreateAt={(time) => onCreate({ date: day.date, time, resourceId: "" })}
              movable={gestures.movable}
              locator={(booking) => weekLocator(container, booking, axis)}
            />
          ))}
        </div>
      </div>
      <CalendarLegend
        hintId={hintId}
        showHint={allEntries.length > 0}
        hint={t("bookingCalendar.weekGrid.moveHint")}
        display={display}
        bookings={allEntries.map((entry) => entry.item)}
      />
      <p className="sr-only" role="status" aria-live="polite">
        {announcement}
      </p>
    </div>
  );
}
