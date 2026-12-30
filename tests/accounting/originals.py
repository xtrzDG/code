import base64
from io import BytesIO

import pikepdf
from PIL import Image


def photo(fmt: str = "PNG") -> bytes:
    output = BytesIO()
    Image.new("RGB", (16, 12), "white").save(output, format=fmt)
    return output.getvalue()


def pdf(*, interactive: bool = False) -> bytes:
    output = BytesIO()
    with pikepdf.Pdf.new() as document:
        document.add_blank_page()
        if interactive:
            # Empty interactive form is enough to test rejection. No executable content.
            document.Root.AcroForm = pikepdf.Dictionary(Fields=pikepdf.Array())
        document.save(output)
    return output.getvalue()


def encoded(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")
