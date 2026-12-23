/**
 * A booking's colour on the time grids, from the palette's tokens only: by
 * its status (ochre waits, olive is confirmed, graphite is done or
 * cancelled, brick did not come) or by its service (each of the
 * business's offers keeps one tone, in the order of its offers, so a
 * service looks the same every day). A block reads its tone from the CSS
 * variable `--block-tone`, which it mixes with the surface.
 */

import type { CSSProperties } from "react";

import type { BookingStatus, BookingView } from "@/components/insights/types";

import type { ColourMode } from "./calendarTypes";

/** The tones a service may take, in order (globals.css; none of them a hue the palette refuses). */
export const SERVICE_TONES = ["--chart-1", "--chart-2", "--chart-3", "--tone-rose", "--success", "--tone-sand"] as const;

/** A booking of no service, by service. */
export const NO_SERVICE_TONE = "--line-strong";

export const STATUS_TONES: Record<BookingStatus, string> = {
  pending: "--warning",
  // Held for its deposit: it waits like a request.
  pending_deposit: "--warning",
  confirmed: "--success",
  completed: "--line-strong",
  no_show: "--danger",
  cancelled: "--line-strong",
};

/** A stable small number of a text (an id the business's offers no longer list). */
function hashOf(text: string): number {
  let hash = 0;
  for (const character of text) {
    hash = (hash * 31 + (character.codePointAt(0) ?? 0)) % 2_147_483_647;
  }
  return hash;
}

/** A service's tone: its place among the business's offers, else one from its id; none: graphite. */
export function serviceTone(serviceId: string | null | undefined, offerIds: readonly string[]): string {
  if (!serviceId) {
    return NO_SERVICE_TONE;
  }
  const index = offerIds.indexOf(serviceId);
  return SERVICE_TONES[(index === -1 ? hashOf(serviceId) : index) % SERVICE_TONES.length] ?? NO_SERVICE_TONE;
}

/** The tone of a booking in the chosen mode. */
export function bookingTone(
  booking: Pick<BookingView, "status" | "service_item_id">,
  mode: ColourMode,
  offerIds: readonly string[],
): string {
  return mode === "service" ? serviceTone(booking.service_item_id, offerIds) : STATUS_TONES[booking.status];
}

/** The style that gives a block (or a legend's dot) its tone. */
export function toneStyle(tone: string): CSSProperties {
  return { "--block-tone": `var(${tone})` } as CSSProperties;
}

export interface ServiceLegendEntry {
  /** The service's id; "" for bookings of no service. */
  key: string;
  title: string | null;
  tone: string;
}

/** The services of the bookings shown, by title, those of no service last. */
export function serviceLegend(
  bookings: readonly Pick<BookingView, "service_item_id" | "service_title">[],
  offerIds: readonly string[],
): ServiceLegendEntry[] {
  const entries = new Map<string, ServiceLegendEntry>();
  for (const booking of bookings) {
    const key = booking.service_item_id ?? "";
    if (!entries.has(key)) {
      entries.set(key, { key, title: key ? (booking.service_title ?? null) : null, tone: serviceTone(key, offerIds) });
    }
  }
  return [...entries.values()].sort((a, b) =>
    a.key === "" ? 1 : b.key === "" ? -1 : (a.title ?? "").localeCompare(b.title ?? ""),
  );
}
