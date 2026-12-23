"""Render a labelled source region in a disposable parser process."""

import io
import multiprocessing
from multiprocessing.connection import Connection

from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.domain.accounting_decisions import CropBox
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.utilities.accounting.upload_validation import restrict_parser

MAX_PREVIEW = 4 * 1024**2


def png_crop(
    media_type: AccountingMediaType, data: bytes, box: CropBox | None
) -> bytes:
    from PIL import Image, ImageOps

    if media_type is AccountingMediaType.PDF:
        import pypdfium2

        pdf = pypdfium2.PdfDocument(data)
        try:
            index = int(box.page) - 1 if box else 0
            page = pdf[index]
            try:
                width, height = page.get_size()
                scale = min(3.0, 1600 / max(width, height))
                bitmap = page.render(scale=scale)
                try:
                    image = bitmap.to_pil().convert("RGB")
                finally:
                    bitmap.close()
            finally:
                page.close()
        finally:
            pdf.close()
    else:
        with Image.open(io.BytesIO(data)) as original:
            image = ImageOps.exif_transpose(original).convert("RGB")
    with image:
        if box:
            if box.right <= box.left or box.bottom <= box.top:
                raise ValueError("Invalid source coordinates.")
            width, height = image.size
            # A little surrounding context keeps the label beside the number.
            region = (
                max(0, int((box.left - 25) * width / 1000)),
                max(0, int((box.top - 25) * height / 1000)),
                min(width, max(1, int((box.right + 25) * width / 1000))),
                min(height, max(1, int((box.bottom + 25) * height / 1000))),
            )
            clipped = image.crop(region)
        else:
            clipped = image.copy()
    with clipped:
        clipped.thumbnail((1100, 800))
        output = io.BytesIO()
        clipped.save(output, format="PNG")
        return output.getvalue()


def render_in_child(
    pipe: Connection, media_type: AccountingMediaType, data: bytes, box: CropBox | None
) -> None:
    restrict_parser()
    try:
        pipe.send_bytes(png_crop(media_type, data, box))
    except Exception:
        raise SystemExit(1) from None
    finally:
        pipe.close()


def preview(media_type: AccountingMediaType, data: bytes, box: CropBox | None) -> bytes:
    ctx = multiprocessing.get_context("spawn")
    reader, writer = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=render_in_child, args=(writer, media_type, data, box))
    proc.start()
    writer.close()
    try:
        if not reader.poll(12):
            raise ValidationFailedError("The source preview is unavailable.")
        return reader.recv_bytes(maxlength=MAX_PREVIEW)
    except OSError, EOFError:
        raise ValidationFailedError("The source preview is unavailable.") from None
    finally:
        reader.close()
        proc.join(timeout=0.2)
        if proc.is_alive():
            proc.kill()
            proc.join()
        proc.close()
