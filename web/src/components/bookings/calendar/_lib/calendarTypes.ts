/**
 * The bookings calendar's API types (GET …/bookings/grid) and its views.
 */

import type { Schema } from "@/api/types";
import type { BookingView } from "@/components/insights/types";

export type BookingGrid = Schema<"BookingGrid">;
export type GridPlace = Schema<"BookingGridPlace">;
export type GridPlaceDay = Schema<"BookingGridPlaceDay">;
type GridDay = Schema<"BookingGridDay">;
export type GridOpenRange = Schema<"GridOpenRange">;

/** A day of the window with its lists filled in (the API leaves empty ones out). */
export interface CalendarDay extends Omit<GridDay, "places" | "business_ranges"> {
  places: GridPlaceDay[];
  business_ranges: GridOpenRange[];
}

/** A window of the calendar with its lists filled in. */
export interface CalendarGrid extends Omit<BookingGrid, "places" | "days" | "bookings"> {
  places: GridPlace[];
  days: CalendarDay[];
  bookings: BookingView[];
}

/** The API's window with every list present, so views never check for a missing one. */
export function filledGrid(grid: BookingGrid): CalendarGrid {
  return {
    ...grid,
    places: grid.places ?? [],
    bookings: grid.bookings ?? [],
    days: (grid.days ?? []).map((day) => ({ ...day, places: day.places ?? [], business_ranges: day.business_ranges ?? [] })),
  };
}

/**
 * Day: places as columns over the hours; Week: the days as columns over
 * the hours; Month: the days with their counts; Occupancy: the load
 * heatmap of a week; Nights: rooms × nights.
 */
export type CalendarView = "day" | "week" | "month" | "occupancy" | "nights";

const CALENDAR_VIEWS: readonly CalendarView[] = ["day", "week", "month", "occupancy", "nights"];

/** What a booking's colour says: its status, or its service. */
export type ColourMode = "status" | "service";

/** The calendar's settings kept in the address: the colours and whether cancelled bookings show. */
export interface CalendarOptions {
  colour: ColourMode;
  showCancelled: boolean;
}

export function isCalendarView(value: string | null | undefined): value is CalendarView {
  return (CALENDAR_VIEWS as readonly string[]).includes(value ?? "");
}

/** What a new booking started on the calendar is filled in with ("" for a place: any). */
export interface CalendarDraft {
  date: string;
  time?: string;
  resourceId: string;
}

/** Where a dragged (or keyboard-moved) booking would land. */
export interface MoveTarget {
  resourceId: string;
  resourceName: string;
  date: string;
  /** "HH:MM" for a time-slot booking; null for a stay (it keeps its nights). */
  time: string | null;
}

/**
 * The window's bookings with the cancelled ones shown (Show cancelled),
 * each once: a booking cancelled or restored a moment ago can sit in both
 * lists until both reload, so the live ones come from the grid and the
 * cancelled ones from either list, the grid's copy first.
 */
export function withCancelled(bookings: readonly BookingView[], cancelled: readonly BookingView[]): BookingView[] {
  const live = bookings.filter((booking) => booking.status !== "cancelled");
  const seen = new Set(live.map((booking) => booking.id));
  const gone = [...bookings, ...cancelled].filter((booking) => {
    if (booking.status !== "cancelled" || seen.has(booking.id)) {
      return false;
    }
    seen.add(booking.id);
    return true;
  });
  return [...live, ...gone];
}

/** The view a day opens in: its nights when every place is a room, else by place and hour. */
export function dayViewOf(places: readonly Pick<GridPlace, "booking_unit">[]): "day" | "nights" {
  return places.length > 0 && places.every((place) => place.booking_unit === "night") ? "nights" : "day";
}
