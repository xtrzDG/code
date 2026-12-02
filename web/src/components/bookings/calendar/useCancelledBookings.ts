"use client";

import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useQuery } from "@/api/useQuery";
import { addDays } from "@/components/insights/dates";
import { useBusiness } from "@/components/business/BusinessContext";

/** Cancelled bookings one window shows at most (a page of the list). */
const CANCELLED_SHOWN = 100;

/**
 * The cancelled bookings of a window, for the time grids' "Show cancelled"
 * (the grid's call leaves them out): one page of the bookings list
 * (GET …/bookings?status=cancelled), test ones only with `includeTest`, as
 * the list filters them. Nothing is read while `enabled` is false.
 */
export function useCancelledBookings(window: { from: string; days: number }, options: { includeTest: boolean; enabled: boolean }) {
  const { business } = useBusiness();
  const businessId = business.id;
  const to = addDays(window.from, window.days - 1);
  const key = queryKeys.bookings.list(businessId, {
    from: window.from,
    to,
    range: "calendar",
    status: "cancelled",
    resourceId: null,
    includeTest: options.includeTest,
  });
  return useQuery(
    key,
    () =>
      api.GET("/v1/businesses/{business_id}/bookings", {
        params: {
          path: { business_id: businessId },
          query: {
            from: window.from,
            to,
            status: "cancelled",
            include_sandbox: options.includeTest ? "true" : undefined,
            order: "earliest_first",
            limit: String(CANCELLED_SHOWN),
          },
        },
      }),
    { enabled: options.enabled, keepPreviousData: true },
  );
}
