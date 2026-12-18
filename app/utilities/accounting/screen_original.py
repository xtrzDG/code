"""Inspect the container structure without executing content or following links."""

import io
from collections.abc import Iterator

import pikepdf
from PIL import Image

from app.schemas.constants.accounting import AccountingMediaType

MAX_PIXELS = 16_000_000
MAX_OBJECTS = 12_000
MAX_PAGES = 100
BLOCKED_KEYS = frozenset(
    {
        "/A",
        "/AA",
        "/OpenAction",
        "/JavaScript",
        "/JS",
        "/EmbeddedFiles",
        "/EmbeddedFile",
        "/Filespec",
        "/RichMedia",
        "/XFA",
        "/AcroForm",
        "/Launch",
        "/Movie",
        "/Sound",
        "/3D",
        "/EF",
        "/Collection",
    }
)
IMAGE_FORMAT = {
    AccountingMediaType.PNG: "PNG",
    AccountingMediaType.JPEG: "JPEG",
    AccountingMediaType.WEBP: "WEBP",
}


def direct_object(value: object) -> pikepdf.Object | None:
    # Native scalar PDF values can also be plain Python ints, strings or null.
    return (
        value if isinstance(value, pikepdf.Object) and not value.is_indirect else None
    )


def children(obj: pikepdf.Object) -> Iterator[pikepdf.Object]:
    if isinstance(obj, (pikepdf.Dictionary, pikepdf.Stream)):
        for key, value in obj.items():
            if key in BLOCKED_KEYS or (
                isinstance(value, pikepdf.Name) and str(value) in BLOCKED_KEYS
            ):
                raise ValueError("Interactive or embedded content.")
            if (direct := direct_object(value)) is not None:
                yield direct
    elif isinstance(obj, pikepdf.Array):
        for member in obj:
            if (direct := direct_object(member)) is not None:
                yield direct


def check_pdf(data: bytes) -> None:
    if not data.startswith(b"%PDF-") or not data.rstrip().endswith(b"%%EOF"):
        raise ValueError("Invalid PDF boundary.")
    with pikepdf.open(io.BytesIO(data), attempt_recovery=False) as pdf:
        if (
            pdf.is_encrypted
            or not 1 <= len(pdf.pages) <= MAX_PAGES
            or len(pdf.objects) > MAX_OBJECTS
        ):
            raise ValueError("Unreadable PDF.")
        pending = list(pdf.objects)
        inspected = 0
        while pending:
            obj = pending.pop()
            inspected += 1
            if inspected > MAX_OBJECTS * 10:
                raise ValueError("PDF is too complex.")
            pending.extend(children(obj))


def inspect_original(media_type: AccountingMediaType, data: bytes) -> None:
    if media_type is AccountingMediaType.PDF:
        check_pdf(data)
        return
    if media_type is AccountingMediaType.JPEG and not data.endswith(b"\xff\xd9"):
        raise ValueError("Invalid JPEG boundary.")
    if media_type is AccountingMediaType.PNG and not data.endswith(b"IEND\xaeB`\x82"):
        raise ValueError("Invalid PNG boundary.")
    if media_type is AccountingMediaType.WEBP and int.from_bytes(
        data[4:8], "little"
    ) + 8 != len(data):
        raise ValueError("Invalid WebP boundary.")
    with Image.open(io.BytesIO(data), formats=[IMAGE_FORMAT[media_type]]) as picture:
        if (
            picture.width * picture.height > MAX_PIXELS
            or getattr(picture, "n_frames", 1) != 1
        ):
            raise ValueError("Image dimensions or animation are unsupported.")
        picture.verify()
    with Image.open(io.BytesIO(data), formats=[IMAGE_FORMAT[media_type]]) as picture:
        picture.load()
