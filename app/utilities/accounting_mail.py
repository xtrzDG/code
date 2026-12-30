"""Opaque, deterministic destination addresses, scoped to one relay domain.

An address can route a delivery. It can never authorize an upload on its own.
"""

import base64
import hmac
import re
from uuid import UUID

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESSIV
from typed_time_provider import Microseconds

from app.schemas.configurations.app_settings import AppSettings
from app.schemas.exceptions.application_errors import (
    AuthenticationRequiredError,
    NotFoundError,
)
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.users.constrained_strings import EmailAddress

PREFIX = "docs-"


def address_cipher(app_settings: AppSettings) -> AESSIV | None:
    key = app_settings.accounting_mail.signing_key
    if not key:
        return None
    return AESSIV(hmac.digest(key.encode(), b"documents/address/v1", "sha512"))


def get_business_forwarding_address(
    business_id: BusinessId, app_settings: AppSettings
) -> EmailAddress | None:
    domain = app_settings.accounting_mail.domain
    cipher = address_cipher(app_settings)
    if not domain or not cipher:
        return None
    opaque = cipher.encrypt(
        UUID(str(business_id).removeprefix("business_")).bytes, [domain.encode()]
    )
    code = base64.b32encode(opaque).decode("ascii").rstrip("=").lower()
    return EmailAddress(f"{PREFIX}{code}@{domain}")


def destination_business(
    address: EmailAddress, settings: AppSettings
) -> BusinessId | None:
    local, _, domain = address.partition("@")
    cipher = address_cipher(settings)
    if (
        cipher is None
        or domain != settings.accounting_mail.domain
        or not local.startswith(PREFIX)
        or len(local) != len(PREFIX) + 52
    ):
        return None
    try:
        opaque = base64.b32decode(local[len(PREFIX) :].upper() + "====")
        identifier = UUID(bytes=cipher.decrypt(opaque, [domain.encode()]))
    except ValueError, InvalidTag:
        return None
    business = BusinessId(f"business_{identifier}")
    # Reject non-canonical base32 padding aliases.
    return (
        business
        if address == get_business_forwarding_address(business, settings)
        else None
    )


def require_relay_signature(
    body: bytes, signature: str, settings: AppSettings, now: Microseconds
) -> None:
    """Authenticate the exact bytes before interpreting sender, address or file."""
    key = settings.accounting_mail.signing_key
    if not key or not settings.accounting_mail.domain:
        raise NotFoundError("Document delivery unavailable.")
    timestamp, _, digest = signature.partition(".")
    if (
        re.fullmatch(r"[0-9]{10}", timestamp) is None
        or re.fullmatch("[0-9a-f]{64}", digest) is None
        or abs(int(now) // 1_000_000 - int(timestamp)) > 300
    ):
        raise AuthenticationRequiredError("Invalid relay signature.")
    mac = hmac.new(key.encode(), b"documents/v1." + timestamp.encode() + b".", "sha256")
    mac.update(body)
    if not hmac.compare_digest(mac.hexdigest(), digest):
        raise AuthenticationRequiredError("Invalid relay signature.")
