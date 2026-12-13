"""Deterministic synthetic document layouts, labels and two offline response streams."""

import hashlib
import json
from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO
from pathlib import Path

import pikepdf
from babel.numbers import get_currency_precision
from PIL import Image, ImageDraw, ImageFont

from app.adapters.llm.accounting_extraction_adapter import PROMPTS, SAFETY, schema
from app.utilities.conversations.llm_model_pins import (
    OPENAI_GPT_5_MINI,
    OPENAI_GPT_5_NANO,
)

SAMPLE_SIZE = 240
CURRENCIES = ("USD", "CAD", "EUR", "GBP", "JPY", "KWD", "CHF", "BHD")
VENDORS = ("Paper Lake", "Oriel Path", "Dune Arch", "Copper Grove", "Juniper Key")
KINDS = ("receipt", "invoice", "receipt", "invoice", "permit", "contract")
CATEGORIES = ("supplies", "services", "transport", "utilities", "fees", "rent")
FIELD_VALUES = (
    "document_date",
    "due_date",
    "expiry_date",
    "currency",
    "tax_id",
    "vendor",
    "category",
)
AMOUNTS = {"total": "amount_minor", "subtotal": "subtotal_minor", "tax": "tax_minor"}
type Labels = dict[str, str | int]


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def save_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def amount(minor: int, currency: str) -> str:
    return format(Decimal(minor).scaleb(-get_currency_precision(currency)), "f")


def labels_for(index: int) -> Labels:
    group = index % 40
    kind = KINDS[index % len(KINDS)] if group < 33 else "receipt"
    vendor = f"{VENDORS[index % len(VENDORS)]} {index + 1:03d}"
    day = date(2026, 10, 1) + timedelta(days=index % 65)
    labels: Labels = {"kind": kind, "vendor": vendor}
    if group != 38:
        labels["document_date"] = day.isoformat()
    if index % 4:
        labels["category"] = CATEGORIES[index % len(CATEGORIES)]
    if index % 3 == 0:
        labels["tax_id"] = f"00-{10000 + index:07d}"
    if kind == "invoice" and index % 3:
        labels["due_date"] = (day + timedelta(days=15 + index % 17)).isoformat()
    if kind in {"permit", "contract"}:
        if index % 5:
            labels["expiry_date"] = (day + timedelta(days=365)).isoformat()
        return labels
    currency = CURRENCIES[(index + index // 40) % len(CURRENCIES)]
    subtotal = 50 + ((index * 1597) % 18000)
    tax = (subtotal * 6 + 50) // 100 if index % 4 else 0
    labels.update(currency=currency, amount_minor=subtotal + tax)
    if group != 39 and (index % 5 or group == 35):
        labels.update(subtotal_minor=subtotal, tax_minor=tax)
    return labels


def printed_lines(labels: Labels, index: int) -> list[str]:
    money = str(labels.get("currency", ""))
    lines = [str(labels["vendor"]), "Document: " + str(labels["kind"]).upper()]
    lines.append(f"Date: {labels.get('document_date', '[damaged]')}")
    optional = {
        "category": "Expense",
        "tax_id": "Tax ID",
        "due_date": "Due",
        "expiry_date": "Expires",
    }
    for key, title in optional.items():
        if key in labels:
            lines.append(f"{title}: {labels[key]}")
    for display, key in (
        ("Subtotal", "subtotal_minor"),
        ("Tax", "tax_minor"),
        ("Total", "amount_minor"),
    ):
        if key in labels:
            lines.append(f"{display}: {money} {amount(int(labels[key]), money)}")
    if index % 40 == 36:
        lines.append(f"Card charge: {'EUR' if money != 'EUR' else 'USD'} 25.55")
    return lines


def source_bytes(lines: list[str], index: int, extension: str) -> bytes:
    output = BytesIO()
    left, top = 20 + index * 17 % 60, 22 + index * 7 % 60
    if extension == "pdf":
        with pikepdf.Pdf.new() as pdf:
            page = pdf.add_blank_page(page_size=(480, 590))
            pdf_font = pikepdf.Dictionary(
                Type=pikepdf.Name("/Font"),
                Subtype=pikepdf.Name("/Type1"),
                BaseFont=pikepdf.Name("/Helvetica"),
            )
            page.Resources = pikepdf.Dictionary(
                Font=pikepdf.Dictionary(F1=pdf.make_indirect(pdf_font))
            )
            commands = [f"BT /F1 11 Tf {left} {590 - top} Td (SYNTHETIC DOCUMENT) Tj"]
            for line in lines:
                commands.append(f"0 -{22 + index % 7} Td ({line}) Tj")
            page.Contents = pdf.make_stream(
                ("\n".join(commands) + "\nET").encode("ascii")
            )
            pdf.save(output, deterministic_id=True)
    else:
        image = Image.new(
            "RGB", (540, 570), ("#fffaf0", "#f4f5f6", "#fffaeb")[index % 3]
        )
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=17 + index % 5)
        for row, line in enumerate(["SYNTHETIC DOCUMENT", *lines]):
            draw.text(
                (left, top + row * (30 + index % 7)), line, fill="#25262a", font=font
            )
        image.save(output, format="JPEG", quality=73 + index % 20)
    return output.getvalue()


def response_text(labels: Labels, index: int, role: int) -> dict[str, object]:
    # Each stream receives the source facts, never the other stream's output.
    reading: dict[str, object] = {field: labels.get(field) for field in FIELD_VALUES}
    currency = str(labels.get("currency", ""))
    reading.update(
        kind=labels["kind"], currencies=[currency] if currency else [], evidence=[]
    )
    for name, key in AMOUNTS.items():
        reading[name] = amount(int(labels[key]), currency) if key in labels else None
    if role:
        reading["vendor"] = str(labels["vendor"]).upper()
    group = index % 40
    # The two readers can agree on a wrong number. Where both other lines
    # exist the decision checks their sum. A lone wrong total may be accepted.
    if group == 35 or index == SAMPLE_SIZE - 1 or (group in {33, 34} and role):
        reading["total"] = amount(int(labels["amount_minor"]) + 15, currency)
    if group == 36:
        other = "EUR" if currency != "EUR" else "USD"
        reading["currencies"] = [currency, other]
        if role:
            reading.update(currency=other, total="25.55", subtotal=None, tax=None)
    return reading


def fixture(
    model: str, role: str, raw: dict[str, object], index: int
) -> dict[str, object]:
    return {
        "id": f"resp_generated_{index}_{role}",
        "object": "response",
        "created_at": 1797033600,
        "model": model,
        "status": "completed",
        "error": None,
        "incomplete_details": None,
        "output": [
            {
                "type": "message",
                "id": f"msg_{role}",
                "role": "assistant",
                "status": "completed",
                "content": [
                    {"type": "output_text", "text": json.dumps(raw), "annotations": []}
                ],
            }
        ],
        "parallel_tool_calls": True,
        "tool_choice": "auto",
        "tools": [],
    }


def write_variants(destination: Path) -> None:
    (destination / "sources").mkdir()
    (destination / "cassettes").mkdir()
    schema_hash = digest(json.dumps(schema(), sort_keys=True).encode())
    cases: list[dict[str, object]] = []
    for index in range(SAMPLE_SIZE):
        group = index % 40
        source_index = index - 5 if group == 37 else index
        labels = labels_for(source_index)
        extension = "jpg" if source_index % 2 else "pdf"
        slug = f"generated-{index:03d}"
        name = f"generated-{source_index:03d}.{extension}"
        content = source_bytes(
            printed_lines(labels, source_index), source_index, extension
        )
        (destination / "sources" / name).write_bytes(content)
        source_hash = digest(content)
        recordings: dict[str, dict[str, object]] = {}
        for stream, (role, model) in enumerate(
            (("primary", OPENAI_GPT_5_MINI), ("verifier", OPENAI_GPT_5_NANO))
        ):
            recordings[role] = {
                "model": model,
                "instructions_sha256": digest(
                    (SAFETY + " " + PROMPTS[stream]).encode()
                ),
                "response": fixture(
                    model, role, response_text(labels, index, stream), index
                ),
            }
        save_json(
            destination / "cassettes" / f"{slug}.json",
            {
                "source_sha256": source_hash,
                "schema_sha256": schema_hash,
                "readings": recordings,
            },
        )
        question = {
            33: "total",
            34: "total",
            35: "total",
            36: "currency",
            37: "duplicate",
        }.get(group)
        state = (
            "needs_one_answer"
            if question
            else ("unreadable" if group == 38 else "auto_accepted")
        )
        cases.append(
            {
                "id": slug,
                "source": name,
                "source_sha256": source_hash,
                "strict": bool(index % 2),
                "duplicate": group == 37,
                "expected_state": state,
                "expected_question": question,
                "labels": labels,
            }
        )
    save_json(destination / "cases.json", cases)
