"use client";

import type { ComponentProps, CSSProperties } from "react";

import { bookingValueText } from "@/app/b/[businessId]/bookings/_lib/bookingList";
import { useBusinessFormat } from "@/components/business/BusinessContext";
import { BOOKING_STATUS } from "@/components/insights/labels";
import { formatLocalTime } from "@/components/insights/dates";
import type { BookingView } from "@/components/insights/types";
import type { PartyWording } from "@/components/insights/usePartyWording";
import { UserContent } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";

import { toneStyle } from "../_lib/bookingColours";
import type { Laned, Span } from "../_lib/dayLayout";
import { blockLayer, blockStyle, type Stacked } from "../_lib/timeGrid";
import { GHOST_CLASS } from "../calendarStyles";
import { bookingSourceKey, ChannelIcon } from "../ChannelIcon";
import { MINUTE_HEIGHT } from "./dayLocate";

/** A block's layer on its column (cancelled under buffers under live bookings), kept in a class so focus can lift it. */
function layerStyle(layer: number): CSSProperties {
  return { "--block-z": String(layer) } as CSSProperties;
}

/** A block's tint, edge and stripe, mixed from its tone (`--block-tone`) and the surface. */
const TONED_BLOCK = "border-[color-mix(in_oklab,var(--block-tone)_45%,transparent)] bg-[color-mix(in_oklab,var(--block-tone)_16%,var(--surface))]";
export const TONE_MARK = "bg-[var(--block-tone)]";

function useBlockTexts(booking: BookingView, party: PartyWording | null) {
  const { t, locale } = useI18n();
  const format = useBusinessFormat();
  const times = [booking.time, booking.end_time].filter(Boolean).map((time) => formatLocalTime(time ?? "", locale));
  const partyText = party ? party.count(booking.party_size, booking.resource_id) : null;
  return {
    name: booking.contact_name ?? t("insights.unknownCustomer"),
    start: times[0] ?? "",
    end: times[1] ?? null,
    times: times.join("–"),
    details: [partyText, booking.service_title, bookingValueText(booking, format.money)].filter(Boolean).join(" · "),
  };
}

/**
 * What the block shows, in the order it shows it, then what it leaves out:
 * its name starts with its visible words, so saying what is on screen
 * reaches it (WCAG 2.5.3, Label in Name).
 */
function useBlockLabel(booking: BookingView, texts: ReturnType<typeof useBlockTexts>, shows: { sideBySide: boolean; nameInline: boolean; details: boolean }) {
  const { t } = useI18n();
  const test = booking.is_sandbox ? [t("bookingCalendar.block.test")] : [];
  const shown = [
    shows.sideBySide ? texts.start : texts.times,
    ...(shows.nameInline ? [texts.name, ...test] : [...test, texts.name]),
    ...(shows.details ? [texts.details] : []),
    ...(shows.sideBySide && texts.end ? [t("bookingCalendar.block.until", { time: texts.end })] : []),
    ...(!shows.details && texts.details ? [texts.details] : []),
  ];
  return t("bookingCalendar.block.label", {
    shown: shown.join(", "),
    place: booking.resource_name,
    status: t(BOOKING_STATUS[booking.status].label),
    source: t(bookingSourceKey(booking)),
  });
}

/**
 * A booking on a time grid in its tone (by status or by service): the
 * time and where it came from, who, and (when tall enough) how many, what
 * for and its value. A cancelled one is faded and struck through. A
 * button: Enter or a click opens it; dragging it, or the arrow keys, move
 * it (useMoveGestures), unless it is cancelled.
 */
export function BookingBlock({
  laned,
  axisStart,
  hintId,
  party,
  tone,
  isMoving,
  onOpen,
  movable,
}: {
  laned: Stacked<BookingView>;
  axisStart: number;
  hintId: string;
  party: PartyWording;
  tone: string;
  /** Its preview is elsewhere: the block stays as a faint trace. */
  isMoving: boolean;
  onOpen: (booking: BookingView) => void;
  movable: Partial<ComponentProps<"button">>;
}) {
  const { t } = useI18n();
  const booking = laned.item;
  const isCancelled = booking.status === "cancelled";
  const texts = useBlockTexts(booking, party);
  const minutes = laned.span.end - laned.span.start;
  // Side by side with others, a block shows when it starts; its end is in its label and on the grid.
  const shows = { sideBySide: laned.lanes > 1, nameInline: minutes < 45, details: minutes >= 60 && texts.details !== "" };
  const label = useBlockLabel(booking, texts, shows);
  return (
    <button
      type="button"
      {...(isCancelled ? { "data-calendar-booking": booking.id } : movable)}
      onClick={() => onOpen(booking)}
      aria-label={label}
      aria-describedby={isCancelled ? undefined : hintId}
      data-tone={tone}
      style={{ ...blockStyle(laned, axisStart), ...layerStyle(blockLayer(laned)), ...toneStyle(tone) }}
      className={cn(
        "group/block absolute z-(--block-z) flex flex-col overflow-hidden rounded-lg border ps-3 pe-1.5 py-1 text-start text-xs leading-tight shadow-sm",
        "transition-[opacity,box-shadow] duration-150 hover:shadow-md focus-visible:z-20 focus-visible:outline-2 focus-visible:-outline-offset-1",
        TONED_BLOCK,
        isCancelled
          ? "cursor-pointer border-dashed opacity-55"
          : "cursor-grab touch-pan-x touch-pan-y select-none [-webkit-touch-callout:none] active:cursor-grabbing",
        isMoving && "opacity-40",
      )}
    >
      <span aria-hidden className={cn("absolute inset-y-1 start-1 w-1 rounded-full", TONE_MARK)} />
      {/* The spaces keep the shown words apart in the text the name is checked against (they take no room in a flex line). */}
      <span className="flex min-w-0 items-center gap-1.5">
        <span className="shrink-0 font-medium text-ink-muted tabular-nums">{shows.sideBySide ? texts.start : texts.times}</span>{" "}
        {shows.nameInline ? (
          <UserContent className={cn("truncate font-semibold text-ink", isCancelled && "line-through")}>{texts.name}</UserContent>
        ) : null}{" "}
        {booking.is_sandbox ? (
          <span className="shrink-0 rounded bg-surface px-1 text-[10px] font-semibold text-ink-subtle uppercase">
            {t("bookingCalendar.block.test")}
          </span>
        ) : null}
        <ChannelIcon booking={booking} className="ms-auto size-3.5 shrink-0 text-ink-subtle" />
      </span>{" "}
      {shows.nameInline ? null : (
        <UserContent className={cn("truncate font-semibold text-ink", isCancelled && "line-through")}>{texts.name}</UserContent>
      )}{" "}
      {shows.details ? <span className="truncate text-ink-muted">{texts.details}</span> : null}
    </button>
  );
}

/** The minutes a booking's place stays blocked after it (its buffer): a quiet hatch under its lane. */
export function BufferBlock({ span, block, axisStart }: { span: Span; block: Stacked<BookingView>; axisStart: number }) {
  return (
    <div
      aria-hidden
      data-calendar-buffer=""
      className="pointer-events-none absolute z-1 rounded-b-md border border-t-0 border-dashed border-line-strong/40"
      style={{
        ...blockStyle({ ...block, span }, axisStart),
        height: Math.max((span.end - span.start) * MINUTE_HEIGHT - 2, 4),
        backgroundImage: "repeating-linear-gradient(135deg, var(--line) 0 2px, transparent 2px 6px)",
      }}
    />
  );
}

/** Where the dragged (or keyboard-moved) booking would land, drawn on its target column. */
export function BlockGhost({ laned, axisStart }: { laned: Laned<BookingView>; axisStart: number }) {
  const texts = useBlockTexts(laned.item, null);
  return (
    <div
      aria-hidden
      data-calendar-ghost=""
      style={{ ...blockStyle({ ...laned, lane: 0, lanes: 1 }, axisStart), zIndex: 30 }}
      className={cn("absolute flex flex-col overflow-hidden rounded-lg px-2 py-1 text-xs leading-tight shadow-lg", GHOST_CLASS)}
    >
      <span className="font-semibold tabular-nums">{texts.times}</span>
      <UserContent className="truncate">{texts.name}</UserContent>
    </div>
  );
}
