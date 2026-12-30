"""Dedicated, non-public mailbox for document attachments."""

from base_typed_string import BaseConstrainedTypedString


class ForwardingDomain(BaseConstrainedTypedString):
    """Lower-case DNS domain leaving room for the opaque local part.

    Example:
        domain = ForwardingDomain("receipts.example.com")
    """

    min_length = 4
    max_length = 196
    pattern = r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$"


class MailDeliveryId(BaseConstrainedTypedString):
    """Stable relay ID, unique per attachment, unchanged on retries.

    Example:
        delivery = MailDeliveryId("message_123-attachment_1")
    """

    min_length = 8
    max_length = 128
    pattern = r"^[a-zA-Z0-9_.:-]+$"
