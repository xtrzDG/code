"""Keep abc order.

Example:
    is_open: IsOpenOnDate = True
"""

AreGridBookingsIncluded = bool
CanCancelManagedBooking = bool
CanRescheduleManagedBooking = bool
# A booking the assistant's create_booking tool makes (its conversation's cap).
IsAssistantToolBooking = bool
# A booking staff added in the cabinet (not the assistant, a guest or the API).
IsBookingAddedByStaff = bool
IsBookingConfirmationQueued = bool
IsCalendarAuthorizationStateConsumed = bool
IsCalendarConnected = bool
IsCalendarIntegrationConfigured = bool
IsClosedAllDay = bool
IsBookingGridTruncated = bool
IsBookingPageSession = bool
IsFullDayAvailability = bool
IsHealthNoteWithheld = bool
IsManagedBookingOver = bool
IsManagedStayAvailable = bool
IsOpenOnDate = bool
IsResourceActive = bool
IsSandboxIncluded = bool
ListsEveryFreeTime = bool
SeesHealthNotes = bool
WasCalendarConnected = bool
# Keep abc order for all non example types, if possible.
