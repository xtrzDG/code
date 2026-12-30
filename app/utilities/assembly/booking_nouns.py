"""
What the AI customer of a booking scenario asks to book: one of the
business's own active services when it has any ("Free 30-minute
consultation"), else the niche's word for what is booked ("master",
"table"). A business set up under a niche that only roughly fits it (a
home-staging company under beauty salons) is then tested on what it
really offers, and its assistant is not marked down for steering a
customer who asked for a "master" to its consultation.
"""

from collections.abc import Sequence

from app.schemas.constants.knowledge import KnowledgeItemKind
from app.schemas.domain.knowledge import KnowledgeItemDocument
from app.schemas.dto.niches import NicheTemplate
from app.utilities.assembly.fact_descriptions import RESOURCE_KIND_NOUNS
from app.utilities.assembly.fact_formatting import read_english_text


def pick_booking_noun(
    niche: NicheTemplate, items: Sequence[KnowledgeItemDocument]
) -> str:
    """The first active service by title, else the niche's noun."""

    services: list[str] = sorted(
        (
            str(item.title)
            for item in items
            if item.is_active and item.kind is KnowledgeItemKind.SERVICE
        ),
        key=str.casefold,
    )
    if services:
        return services[0]

    return (
        read_english_text(niche.resource_nouns)
        or RESOURCE_KIND_NOUNS[niche.resource_kind]
    )
