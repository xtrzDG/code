"""Screen bounded originals in a fresh, time- and memory-limited parser."""

import base64
import binascii
import multiprocessing
import os
import resource
import sys

from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.accounting.constrained_strings import AccountingFileBase64

MAX_DOCUMENT_BYTES = 5 * 1024 * 1024


def restrict_parser() -> None:
    os.environ.clear()
    resource.setrlimit(resource.RLIMIT_CPU, (8, 9))
    if sys.platform == "linux":
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2, 512 * 1024**2))


def inspect_in_child(media_type: AccountingMediaType, content: bytes) -> None:
    restrict_parser()
    from app.utilities.accounting.screen_original import inspect_original

    try:
        inspect_original(media_type, content)
    except Exception:
        # Parser messages and any embedded file text must not reach the logs.
        raise SystemExit(1) from None


def read_original(
    media_type: AccountingMediaType, encoded: AccountingFileBase64
) -> bytes:
    try:
        data = base64.b64decode(str(encoded), validate=True)
    except ValueError, binascii.Error:
        raise ValidationFailedError("The document is not valid base64.") from None
    if not data or len(data) > MAX_DOCUMENT_BYTES:
        raise ValidationFailedError("The document must be at most 5 MiB.")
    process = multiprocessing.get_context("spawn").Process(
        target=inspect_in_child, args=(media_type, data)
    )
    process.start()
    try:
        process.join(timeout=12)
        if process.is_alive():
            process.kill()
            process.join()
            raise ValidationFailedError("The document could not be read safely.")
        if process.exitcode != 0:
            raise ValidationFailedError(
                "Upload a readable static PDF or a JPEG, PNG or WebP photo."
            )
    finally:
        process.close()
    return data
