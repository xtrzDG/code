"use client";

import type { ComponentProps, MouseEvent, PointerEvent } from "react";

import type { BookingView } from "@/components/insights/types";
import type { PartyWording } from "@/components/insights/usePartyWording";
import { useI18n } from "@/i18n/client";
import { formatLocalTime } from "@/components/insights/dates";
import { cn } from "@/lib/cn";

import { durationOf } from "../_lib/calendarMoves";
import type { GridOpenRange, MoveTarget } from "../_lib/calendarTypes";
import { minuteOfTime, timeOfMinute, type Laned, type Span } from "../_lib/dayLayout";
import { bufferSpan } from "../_lib/timeGrid";
import { CLOSED_STYLE } from "../calendarStyles";
import type { Locate, MovePreview } from "../useMoveGestures";
import { BlockGhost, BookingBlock, BufferBlock } from "./BookingBlock";
import { HOUR_HEIGHT, MINUTE_HEIGHT, minuteAtClick } from "./dayLocate";

/** Hour lines every hour, a fainter one at each half hour and a faint one at each quarter. */
const HOUR_LINES = {
  backgroundImage: [
    "linear-gradient(to bottom, var(--line) 1px, transparent 1px)",
    "linear-gradient(to bottom, color-mix(in oklab, var(--line) 60%, transparent) 1px, transparent 1px)",
    "linear-gradient(to bottom, color-mix(in oklab, var(--line) 28%, transparent) 1px, transparent 1px)",
  ].join(", "),
  backgroundSize: `100% ${HOUR_HEIGHT}px, 100% ${HOUR_HEIGHT / 2}px, 100% ${HOUR_HEIGHT / 4}px`,
};

/** The ghost of the booking being moved, when `isHere` says it would land on this column. */
export function ghostOn(preview: MovePreview | null, isHere: (target: MoveTarget) => boolean): Laned<BookingView> | null {
  if (!preview || preview.target.time === null || !isHere(preview.target)) {
    return null;
  }
  const start = minuteOfTime(preview.target.time) ?? 0;
  const duration = durationOf(preview.booking);
  return {
    item: { ...preview.booking, time: preview.target.time, end_time: timeOfMinute(start + duration) },
    span: { start, end: Math.min(start + duration, 1440) },
    lane: 0,
    lanes: 1,
  };
}

/**
 * One column of a time grid (a place of the day, a day of the week): its
 * open hours on a hatched closed background (breaks stay hatched), hour,
 * half-hour and quarter lines, the "now" line today, its bookings in lanes
 * with their buffers, and the preview of a booking being moved here. A
 * click on free space starts a new booking there, at that quarter of an hour.
 */
export function TimeColumn({
  attributes,
  date,
  axis,
  openRanges,
  laned,
  ghost,
  movingId,
  nowMinute,
  hintId,
  party,
  toneOf,
  onOpen,
  onCreateAt,
  movable,
  locator,
  className,
  cascade = false,
}: {
  /** The column's data attributes (where a dragged booking finds it). */
  attributes: Record<`data-${string}`, string>;
  date: string;
  axis: Span;
  openRanges: readonly GridOpenRange[];
  laned: readonly Laned<BookingView>[];
  ghost: Laned<BookingView> | null;
  movingId: string | null;
  nowMinute: number | null;
  hintId: string;
  party: PartyWording;
  toneOf: (booking: BookingView) => string;
  onOpen: (booking: BookingView) => void;
  onCreateAt: (time: string) => void;
  movable: (booking: BookingView, makeLocate: (event: PointerEvent<HTMLElement>) => Locate) => Partial<ComponentProps<"button">>;
  locator: (booking: BookingView) => (event: PointerEvent<HTMLElement>) => Locate;
  className?: string;
  /** Overlapping bookings lie over one another (the week), not side by side (the day). */
  cascade?: boolean;
}) {
  const { t, locale } = useI18n();
  const height = (axis.end - axis.start) * MINUTE_HEIGHT;

  const create = (event: MouseEvent<HTMLDivElement>) => {
    if ((event.target as HTMLElement).closest("[data-calendar-booking]")) {
      return;
    }
    onCreateAt(timeOfMinute(minuteAtClick(event.clientY, event.currentTarget, axis)));
  };

  return (
    <div
      {...attributes}
      onClick={create}
      className={cn("relative cursor-cell border-e border-line bg-surface-muted last:border-e-0", className)}
      style={{ height, ...CLOSED_STYLE }}
    >
      {openRanges.map((range) => (
        <div
          key={`${range.opens_at}-${range.closes_at}`}
          aria-hidden
          data-calendar-open=""
          className="absolute inset-x-0 bg-surface"
          style={{ top: (Math.max(range.opens_at, axis.start) - axis.start) * MINUTE_HEIGHT, height: (Math.min(range.closes_at, axis.end) - Math.max(range.opens_at, axis.start)) * MINUTE_HEIGHT }}
        />
      ))}
      <div aria-hidden className="pointer-events-none absolute inset-0" style={HOUR_LINES} />
      {nowMinute !== null && nowMinute >= axis.start && nowMinute <= axis.end ? (
        <div
          aria-hidden
          data-calendar-now=""
          className="pointer-events-none absolute inset-x-0 z-20 h-0.5 bg-accent-solid before:absolute before:-top-1 before:-start-1 before:size-2.5 before:rounded-full before:bg-accent-solid"
          style={{ top: (nowMinute - axis.start) * MINUTE_HEIGHT }}
          title={t("bookingCalendar.day.now", { time: formatLocalTime(timeOfMinute(nowMinute), locale) })}
        />
      ) : null}
      {laned.map((entry) => {
        const buffer = bufferSpan(entry.item, entry.span, date);
        return buffer ? <BufferBlock key={`buffer-${entry.item.id}`} span={buffer} lane={entry.lane} lanes={entry.lanes} axisStart={axis.start} cascade={cascade} /> : null;
      })}
      {laned.map((entry) => (
        <BookingBlock
          key={entry.item.id}
          laned={entry}
          axisStart={axis.start}
          hintId={hintId}
          party={party}
          tone={toneOf(entry.item)}
          cascade={cascade}
          isMoving={movingId === entry.item.id}
          onOpen={onOpen}
          movable={movable(entry.item, locator(entry.item))}
        />
      ))}
      {ghost ? <BlockGhost laned={ghost} axisStart={axis.start} /> : null}
    </div>
  );
}

/** The hours down the side of the grid, in the locale's clock. */
export function TimeGutter({ axis }: { axis: Span }) {
  const { locale } = useI18n();
  const hours: number[] = [];
  for (let minute = Math.ceil(axis.start / 60) * 60; minute < axis.end; minute += 60) {
    hours.push(minute);
  }
  return (
    <div aria-hidden className="sticky start-0 z-20 border-e border-line bg-surface" style={{ height: (axis.end - axis.start) * MINUTE_HEIGHT }}>
      {hours.map((minute) => (
        <span
          key={minute}
          className="absolute end-1.5 -translate-y-1/2 text-[11px] text-ink-subtle tabular-nums first:translate-y-0.5"
          style={{ top: (minute - axis.start) * MINUTE_HEIGHT }}
        >
          {formatLocalTime(timeOfMinute(minute), locale)}
        </span>
      ))}
    </div>
  );
}
