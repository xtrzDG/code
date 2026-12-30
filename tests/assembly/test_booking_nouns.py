"""What a booking scenario's AI customer books: a service, else the niche's noun."""

from app.registries.niches.niche_template_registry import NicheTemplateRegistry
from app.schemas.constants.knowledge import KnowledgeItemKind
from app.schemas.constants.niches import NicheKey
from app.schemas.domain.knowledge import KnowledgeItemDocument
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.knowledge.strings import KnowledgeTitle
from app.utilities.assembly.booking_nouns import pick_booking_noun

BUSINESS: BusinessId = BusinessId()


def item(
    title: str, kind: KnowledgeItemKind, is_active: bool = True
) -> KnowledgeItemDocument:
    return KnowledgeItemDocument(
        business_id=BUSINESS,
        kind=kind,
        title=KnowledgeTitle(title),
        is_active=is_active,
    )


def test_a_business_with_services_is_asked_for_its_first_active_service() -> None:
    salon = NicheTemplateRegistry().get(NicheKey.BEAUTY_SALON)
    items = [
        item("Staging package", KnowledgeItemKind.PACKAGE),
        item("Vacant home staging", KnowledgeItemKind.SERVICE, is_active=False),
        item("free consultation / walkthrough", KnowledgeItemKind.SERVICE),
        item("Occupied home staging", KnowledgeItemKind.SERVICE),
    ]

    assert pick_booking_noun(salon, items) == "free consultation / walkthrough"


def test_without_services_the_niche_noun_stays() -> None:
    restaurant = NicheTemplateRegistry().get(NicheKey.RESTAURANT)
    menu = [item("Khachapuri", KnowledgeItemKind.MENU_ITEM)]

    assert pick_booking_noun(restaurant, menu) == "table"
