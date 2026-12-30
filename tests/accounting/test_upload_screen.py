import pytest

from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.accounting.constrained_strings import AccountingFileBase64
from app.utilities.accounting.upload_validation import read_original
from tests.accounting.originals import encoded, pdf, photo


@pytest.mark.parametrize(
    ("media", "data"),
    [
        (AccountingMediaType.PNG, photo("PNG")),
        (AccountingMediaType.JPEG, photo("JPEG")),
        (AccountingMediaType.WEBP, photo("WEBP")),
        (AccountingMediaType.PDF, pdf()),
    ],
)
def test_accepts_valid_static_originals_without_changing_bytes(
    media: AccountingMediaType, data: bytes
) -> None:
    assert read_original(media, AccountingFileBase64(encoded(data))) == data


@pytest.mark.parametrize(
    ("media", "data"),
    [
        (AccountingMediaType.PNG, pdf()),
        (AccountingMediaType.PDF, b"%PDF-unreadable%%EOF"),
        (AccountingMediaType.PDF, pdf(interactive=True)),
        (AccountingMediaType.PNG, photo()[:-16]),
        (AccountingMediaType.JPEG, photo("JPEG") + b"tail"),
        (AccountingMediaType.PNG, b"<html></html>"),
    ],
)
def test_refuses_mismatched_or_active_files(
    media: AccountingMediaType, data: bytes
) -> None:
    with pytest.raises(ValidationFailedError):
        read_original(media, AccountingFileBase64(encoded(data)))


def test_decoded_limit_and_corrupt_base64() -> None:
    for text in ("####", encoded(bytes(5 * 1024**2 + 1))):
        with pytest.raises(ValidationFailedError):
            read_original(AccountingMediaType.PNG, AccountingFileBase64(text))
