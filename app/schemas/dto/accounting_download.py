from collections.abc import Iterable
from dataclasses import dataclass

from app.schemas.typings.messaging.constrained_strings import (
    EmailAttachmentFileName,
    EmailAttachmentMediaType,
)


@dataclass(frozen=True)
class DocumentDownload:
    """An authenticated attachment with a generated safe filename and MIME type."""

    name: EmailAttachmentFileName
    media_type: EmailAttachmentMediaType
    chunks: Iterable[bytes]


def download(name: str, media_type: str, chunks: Iterable[bytes]) -> DocumentDownload:
    return DocumentDownload(
        EmailAttachmentFileName(name), EmailAttachmentMediaType(media_type), chunks
    )
