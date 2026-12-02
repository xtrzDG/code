"use client";

import { useEffect, useId, useRef } from "react";

import { IconCalendar } from "@/components/icons";
import { formatLocalDate } from "@/components/insights/dates";
import type { BookingView } from "@/components/insights/types";
import { usePartyWording } from "@/components/insights/usePartyWording";
import { ButtonLink, EmptyState } from "@/components/ui";
import { useBusiness } from "@/components/business/BusinessContext";
import { localeDirection } from "@/i18n/config";
import { useI18n } from "@/i18n/client";
import { businessPath } from "@/lib/navigation";

import type { CalendarDraft, CalendarGrid, MoveTarget } from "../_lib/calendarTypes";
import { placeLoad, SLOT_MINUTES, timeAxis, timeOfMinute, type Span } from "../_lib/dayLayout";
import { columnEntries, stackColumn } from "../_lib/timeGrid";
import { CalendarLegend, type CalendarDisplay } from "../CalendarLegend";
import { useMoveAnnouncement } from "../useMoveAnnouncement";
import { useMoveGestures } from "../useMoveGestures";
import { useSwipe } from "../useSwipe";
import { ghostOn, TimeColumn, TimeGutter } from "./DayColumn";
import { DayColumnHeader } from "./DayColumnHeader";
import { dayLocator, MINUTE_HEIGHT } from "./dayLocate";

/**
 * One day by place (Bookings → Day): places booked by time are columns
 * (one column when the business has one place) and the rows are the hours
 * they open (and any booking outside them). Bookings are blocks in their
 * tone, side by side where they overlap; drag one (or focus it and use the
 * arrows, then Enter) to move it to another time or place, with Undo. A
 * click on free space starts a new booking there. Today opens scrolled to
 * now; on a phone a sideways swipe turns the day.
 */
export function DayView({
  grid,
  date,
  nowMinute,
  display,
  onOpen,
  onCreate,
  onMove,
  onShift,
}: {
  grid: CalendarGrid;
  date: string;
  /** The business's minute of the day when `date` is today; null otherwise. */
  nowMinute: number | null;
  display: CalendarDisplay;
  onOpen: (booking: BookingView) => void;
  onCreate: (draft: CalendarDraft) => void;
  onMove: (booking: BookingView, target: MoveTarget) => Promise<boolean>;
  onShift: (step: -1 | 1) => void;
}) {
  const { t, locale } = useI18n();
  const { business } = useBusiness();
  const party = usePartyWording();
  const hintId = useId();
  const scrollRef = useRef<HTMLDivElement>(null);
  const nowRef = useRef(nowMinute);

  const day = grid.days.find((item) => item.date === date) ?? grid.days[0];
  const places = grid.places.filter((place) => place.booking_unit === "time_slot");
  const placeDays = new Map((day?.places ?? []).map((placeDay) => [placeDay.resource_id, placeDay]));
  const placeIds = new Set(places.map((place) => place.id));
  const entries = columnEntries(grid.bookings, date, (booking) => placeIds.has(booking.resource_id));
  const ranges = [...(day?.business_ranges ?? []), ...places.flatMap((place) => placeDays.get(place.id)?.open_ranges ?? [])];
  const axis: Span = timeAxis(ranges, entries.map((entry) => entry.span));
  const gestures = useMoveGestures({
    onMove,
    places: places.map((place) => ({ id: place.id, name: place.name })),
    bounds: { firstMinute: axis.start, lastMinute: axis.end - SLOT_MINUTES, firstDate: date, lastDate: date },
    forwardKey: localeDirection(locale) === "rtl" ? "ArrowLeft" : "ArrowRight",
    scroller: () => scrollRef.current,
  });
  const announcement = useMoveAnnouncement(gestures.preview, gestures.isCancelled);
  const swipe = useSwipe({ onSwipe: onShift, isRtl: localeDirection(locale) === "rtl", isBusy: () => gestures.preview !== null });

  useEffect(() => {
    nowRef.current = nowMinute;
  });
  // A day opens at its first hour; today, a little above now.
  useEffect(() => {
    const element = scrollRef.current;
    const now = nowRef.current;
    if (element) {
      element.scrollTop = now === null ? 0 : Math.max((now - axis.start) * MINUTE_HEIGHT - element.clientHeight / 3, 0);
    }
  }, [date, axis.start]);

  if (places.length === 0) {
    return (
      <EmptyState
        icon={<IconCalendar className="size-6" />}
        title={t("bookingCalendar.day.noPlacesTitle")}
        description={t("bookingCalendar.day.noPlacesDescription")}
        action={
          <ButtonLink variant="secondary" href={`${businessPath(business.id, "assistant/knowledge")}/resources`}>
            {t("bookingCalendar.day.toPlaces")}
          </ButtonLink>
        }
      />
    );
  }

  // A place whose bookings overlap gets wider, so side-by-side blocks stay readable.
  const lanedByPlace = new Map(places.map((place) => [place.id, stackColumn(entries.filter((entry) => entry.item.resource_id === place.id), false)]));
  const lanesOf = (placeId: string) => (lanedByPlace.get(placeId) ?? []).filter((entry) => !entry.isUnder).map((entry) => entry.lanes);
  const widths = places.map((place) => 9 + 4.5 * (Math.min(Math.max(1, ...lanesOf(place.id)), 3) - 1));
  const firstOpen = (placeId: string) => placeDays.get(placeId)?.open_ranges?.[0]?.opens_at ?? axis.start;
  const container = () => scrollRef.current;
  return (
    <div className="space-y-3">
      <div
        ref={scrollRef}
        role="region"
        tabIndex={-1}
        aria-label={t("bookingCalendar.day.label", { date: formatLocalDate(date, locale, { weekday: "long", day: "numeric", month: "long" }) })}
        data-calendar-day={date}
        {...swipe}
        className="relative max-h-[min(70vh,46rem)] overflow-auto overscroll-contain rounded-2xl border border-line bg-surface max-lg:max-h-[calc(100dvh-15rem)]"
      >
        <div
          className="grid w-full"
          style={{ gridTemplateColumns: `4rem ${widths.map((width) => `minmax(${width}rem, ${width}fr)`).join(" ")}`, minWidth: `calc(4rem + ${widths.reduce((sum, width) => sum + width, 0)}rem)` }}
        >
          <div className="sticky start-0 top-0 z-40 border-e border-b border-line bg-surface" />
          {places.map((place) => {
            const placeDay = placeDays.get(place.id);
            const spans = entries.filter((entry) => entry.item.resource_id === place.id && entry.item.status !== "cancelled").map((entry) => entry.span);
            return (
              <DayColumnHeader
                key={place.id}
                place={place}
                load={placeDay ? placeLoad(placeDay, spans) : { share: null, count: spans.length }}
                onCreate={() => onCreate({ date, time: timeOfMinute(firstOpen(place.id)), resourceId: place.id })}
              />
            );
          })}
          <TimeGutter axis={axis} />
          {places.map((place) => (
            <TimeColumn
              key={place.id}
              attributes={{ "data-calendar-column": place.id, "data-place-name": place.name }}
              date={date}
              axis={axis}
              openRanges={placeDays.get(place.id)?.open_ranges ?? []}
              laned={lanedByPlace.get(place.id) ?? []}
              ghost={ghostOn(gestures.preview, (target) => target.resourceId === place.id && target.date === date)}
              movingId={gestures.preview?.booking.id ?? null}
              nowMinute={nowMinute}
              hintId={hintId}
              party={party}
              toneOf={display.toneOf}
              onOpen={onOpen}
              onCreateAt={(time) => onCreate({ date, time, resourceId: place.id })}
              movable={gestures.movable}
              locator={(booking) => dayLocator(container, booking, date, axis)}
            />
          ))}
        </div>
      </div>
      <CalendarLegend hintId={hintId} showHint={entries.length > 0} display={display} bookings={entries.map((entry) => entry.item)} />
      <p className="sr-only" role="status" aria-live="polite">
        {announcement}
      </p>
    </div>
  );
}
