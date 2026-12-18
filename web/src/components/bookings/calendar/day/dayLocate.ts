/**
 * Where a booking dragged on a time grid would land: the place column of
 * the day (or the day column of the week) under, or nearest to, the
 * pointer, and the start its top edge would have, to a quarter of an hour,
 * kept inside the grid's hours.
 */

import type { PointerEvent } from "react";

import type { BookingView } from "@/components/insights/types";

import { durationOf } from "../_lib/calendarMoves";
import { clampStart, snapMinutes, timeOfMinute, type Span } from "../_lib/dayLayout";
import type { Locate } from "../useMoveGestures";

/** One hour of the time grids is this tall (px); a quarter of an hour, 14 px. */
export const HOUR_HEIGHT = 56;
export const MINUTE_HEIGHT = HOUR_HEIGHT / 60;

interface Column {
  element: HTMLElement;
  rect: DOMRect;
}

/** The column under `x` matching `selector`, or the nearest one (a pointer past the last column). */
function columnAt(container: HTMLElement | null, x: number, selector: string): Column | null {
  let nearest: Column | null = null;
  let nearestDistance = Number.POSITIVE_INFINITY;
  for (const element of container?.querySelectorAll<HTMLElement>(selector) ?? []) {
    const rect = element.getBoundingClientRect();
    const distance = x < rect.left ? rect.left - x : x > rect.right ? x - rect.right : 0;
    if (distance < nearestDistance) {
      nearestDistance = distance;
      nearest = { element, rect };
    }
  }
  return nearest;
}

/** The start a booking grabbed `grabY` px below its top would have with the pointer at `y` over `column`. */
function startAt(column: Column, y: number, grabY: number, duration: number, axis: Span): string {
  return timeOfMinute(clampStart(snapMinutes(axis.start + (y - grabY - column.rect.top) / MINUTE_HEIGHT), duration, axis));
}

/** The locator of a booking grabbed on the day grid (the grab point stays under the pointer). */
export function dayLocator(
  container: () => HTMLElement | null,
  booking: BookingView,
  date: string,
  axis: Span,
): (event: PointerEvent<HTMLElement>) => Locate {
  return (event) => {
    const grabY = event.clientY - event.currentTarget.getBoundingClientRect().top;
    const duration = durationOf(booking);
    return (x, y) => {
      const column = columnAt(container(), x, "[data-calendar-column]");
      if (!column) {
        return null;
      }
      const { calendarColumn = "", placeName = "" } = column.element.dataset;
      return { resourceId: calendarColumn, resourceName: placeName, date, time: startAt(column, y, grabY, duration, axis) };
    };
  };
}

/** The locator of a booking grabbed on the week's grid: the day under the pointer, its own place kept. */
export function weekLocator(
  container: () => HTMLElement | null,
  booking: BookingView,
  axis: Span,
): (event: PointerEvent<HTMLElement>) => Locate {
  return (event) => {
    const grabY = event.clientY - event.currentTarget.getBoundingClientRect().top;
    const duration = durationOf(booking);
    return (x, y) => {
      const column = columnAt(container(), x, "[data-calendar-date]");
      const date = column?.element.dataset.calendarDate;
      if (!column || !date) {
        return null;
      }
      return { resourceId: booking.resource_id, resourceName: booking.resource_name, date, time: startAt(column, y, grabY, duration, axis) };
    };
  };
}

/** The quarter of an hour clicked in a column (rounded down, so the click falls inside it). */
export function minuteAtClick(clientY: number, column: HTMLElement, axis: Span): number {
  const offset = (clientY - column.getBoundingClientRect().top) / MINUTE_HEIGHT;
  return Math.min(Math.max(axis.start + Math.floor(offset / 15) * 15, axis.start), axis.end - 15);
}
