import type { ReasonMessages } from "@/api/errors";

/** The same linked calendar can refuse a new booking or the confirmation of a hold. */
export const CALENDAR_REFUSAL_MESSAGES: ReasonMessages = {
  calendar_unverified: () => ({ key: "bookings.errors.calendarUnverified" }),
  taken: (reason) => ({ key: "bookings.errors.taken", values: { day: reason.details[0] ?? "" } }),
};
