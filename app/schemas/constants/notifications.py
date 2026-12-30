from enum import StrEnum


class StaffAlertEvent(StrEnum):
    """
    What staff can be told about: a conversation passed to a person, a new
    request, a booking (new, moved or cancelled). Each staff contact and
    each cabinet user chooses which of them reach them.
    """

    HANDOFF = "handoff"
    LEAD = "lead"
    BOOKING = "booking"


class StaffLinkTarget(StrEnum):
    """
    The cabinet page a notification link opens (after sign-in). REPORT is a
    stored digest or monthly report on the Reports page (owners), where its
    reader also turns the summaries off; OVERVIEW is the business's
    Overview (a milestone's celebration waits there). The activation
    reminders open SETUP (the guided setup, at the saved step), CHANNELS,
    SHARE (the link and QR card on the Channels page) and BILLING (where
    the done-for-you setup is chosen). ACCOUNT_SECURITY is the person's
    Account → Security page (their sessions: a sign-in from a new device);
    PRIVACY is Settings → Privacy (a full export was downloaded);
    INTEGRATIONS is Settings → Integrations (a webhook was switched off).
    Link targets live only in signed links, never in stored documents.
    """

    CONVERSATION = "conversation"
    LEAD = "lead"
    BOOKING = "booking"
    NOTIFICATIONS = "notifications"
    REPORT = "report"
    OVERVIEW = "overview"
    SETUP = "setup"
    CHANNELS = "channels"
    SHARE = "share"
    BILLING = "billing"
    ACCOUNT_SECURITY = "account_security"
    PRIVACY = "privacy"
    INTEGRATIONS = "integrations"


class DocumentLinkTarget(StrEnum):
    """A private destination in the signed token, projected onto a v1 cabinet target."""

    DOCUMENTS = "documents"


type SignedLinkTarget = StaffLinkTarget | DocumentLinkTarget


class StaffTextStyle(StrEnum):
    """
    How much a staff notification says. DETAILED (Telegram and WhatsApp,
    chats the staff member linked): the summary, the customer's name and
    phone. BRIEF (e-mail, SMS, a device notification, all readable on a
    locked screen): what happened and the link, nothing about the customer.
    """

    DETAILED = "detailed"
    BRIEF = "brief"


class WebPushUrgency(StrEnum):
    """How soon a push service should wake the device (RFC 8030 Urgency)."""

    NORMAL = "normal"
    HIGH = "high"


class StaffBookingChange(StrEnum):
    """
    What happened to a booking staff are told about; CALENDAR_CONFLICT: a
    calendar outside the platform made its time busy after it was booked.
    """

    CREATED = "created"
    MOVED = "moved"
    CANCELLED = "cancelled"
    CALENDAR_CONFLICT = "calendar_conflict"
