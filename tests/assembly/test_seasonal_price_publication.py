"""A checked room tariff, including its seasons, is the only price a guest gets."""

from datetime import date

import pytest
from typed_time_provider import Microseconds

from app.registries.niches.niche_template_registry import NicheTemplateRegistry
from app.schemas.constants.assistants import AssistantVersionStatus
from app.schemas.constants.knowledge import KnowledgeItemKind
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.knowledge import KnowledgeItemDocument, OfferPrice
from app.schemas.dto.knowledge_admin import KnowledgeItemPatch
from app.schemas.typings.assistants.prefixed_id import AssistantVersionId
from app.schemas.typings.bookings.constrained_integers import NightCount
from app.schemas.typings.knowledge.strings import KnowledgeTitle
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from app.use_cases.assistants.publish_offer_prices import publish_offer_prices
from app.utilities.assembly.archived_room_rates import read_archived_price
from app.utilities.bookings.stay_quotes import quote_stay
from app.utilities.knowledge.knowledge_item_patches import patch_knowledge_item
from app.utilities.knowledge.knowledge_item_views import to_item_details
from app.utilities.knowledge.offer_prices import (
    checked_item,
    drafted_item,
    price_snapshot,
    stage_price,
)
from tests.assembly.international_business_seeds import seed_online_shop
from tests.assembly.testbed import AssemblyTestbed
from tests.bookings.hotel_fixture import GuestHouse, season


def edit_season(
    business: BusinessDocument, item: KnowledgeItemDocument, amount: int | None
) -> KnowledgeItemDocument:
    rates = [] if amount is None else [season("07-01", "08-31", amount, "Summer")]
    return patch_knowledge_item(
        business,
        NicheTemplateRegistry().get(business.niche_key),
        item,
        KnowledgeItemPatch(seasonal_rates=rates),
        Microseconds(int(item.updated_at) + 1),
    )


def test_saved_season_only_changes_the_guest_quote_after_publication() -> None:
    house = GuestHouse()
    business = house.business.model_copy(
        update={"published_assistant_version_id": AssistantVersionId()}
    )
    snapshot = price_snapshot([house.deluxe])
    saved = edit_season(business, house.deluxe, 65000)
    house.world.knowledge_repo.save(saved)
    quote = house.price("Deluxe room", "2027-07-05", 1).stay_quotes[0]
    assert quote.total_minor == 30000
    assert saved.draft_price is not None
    assert drafted_item(saved).seasonal_rates[0].nightly_rate_minor == 65000
    old = checked_item(saved, snapshot)
    assert old.seasonal_rates[0].nightly_rate_minor == 30000
    assert checked_item(saved, {}).seasonal_rates == []
    view = to_item_details(saved, business.currency_code, LanguageTag("en"))
    assert view.seasonal_rates == drafted_item(saved).seasonal_rates
    assert view.pending_price is not None
    assert view.pending_price.customer_seasonal_rates == house.deluxe.seasonal_rates


@pytest.mark.parametrize("legacy", ["structured", "v11", "v12"])
def test_publish_seasons_and_rollback_keep_a_later_price_removal(legacy: str) -> None:
    bed = AssemblyTestbed()
    seed = seed_online_shop(bed)
    house = GuestHouse()
    room = house.deluxe.model_copy(
        update={
            "business_id": seed.id,
            "created_at": bed.wall_clock.now_unix(),
            "updated_at": bed.wall_clock.now_unix(),
        }
    )
    bed.knowledge_repo.save(room)
    first = bed.assemble(seed.id)
    previous = bed.version(seed.id, first.id)
    previous.status = AssistantVersionStatus.PUBLISHED
    owner = seed.model_copy(update={"published_assistant_version_id": first.id})
    changed = edit_season(owner, room, 65000)
    bed.knowledge_repo.save(changed)
    second = bed.assemble(seed.id)
    checked = bed.version(seed.id, second.id)
    cleared = edit_season(owner, changed, None)
    bed.knowledge_repo.save(cleared)
    publish_offer_prices(bed.knowledge_repo, checked, [previous])

    def live_amount() -> int:
        stored = bed.knowledge_repo.get(seed.id, room.id)
        assert stored is not None
        quote = quote_stay(stored, date(2027, 7, 5), NightCount(1), seed.currency_code)
        assert quote is not None
        assert drafted_item(stored).seasonal_rates == []
        return int(quote.total_minor)

    assert live_amount() == 65000
    if legacy == "v11":
        previous.offer_prices = None
    elif legacy == "v12":
        old_prices = previous.offer_prices
        assert old_prices is not None
        old_prices[room.id] = OfferPrice(
            amount_minor=room.price_minor, currency_code=room.currency_code
        )
        previous.offer_prices = old_prices
    previous.status = AssistantVersionStatus.ARCHIVED
    publish_offer_prices(bed.knowledge_repo, previous, [checked])
    assert live_amount() == 30000


def test_old_base_only_draft_preserves_existing_room_seasons() -> None:
    room = GuestHouse().deluxe
    old = OfferPrice.model_validate_json('{"amount_minor":25000,"currency_code":"GEL"}')
    room.draft_price = old
    draft = drafted_item(room)
    assert draft.price_minor == 25000
    assert draft.seasonal_rates == room.seasonal_rates


def test_a_currency_change_shows_both_seasonal_currencies() -> None:
    house = GuestHouse()
    old = house.deluxe
    saved = stage_price(
        old.model_copy(update={"currency_code": CurrencyCode("USD")}), old
    )
    view = to_item_details(saved, house.business.currency_code, LanguageTag("en"))
    assert view.currency_code == "USD"
    assert view.pending_price is not None
    assert view.pending_price.customer_currency_code == "GEL"
    assert view.pending_price.customer_seasonal_rates == old.seasonal_rates


@pytest.mark.parametrize(
    "legacy",
    [
        "Price: 200.00 GEL; Nightly rate by season: 07-01 to 08-31 650.00 USD",
        "Price: 200.00 GEL; Nightly rate by season: 02-31 to 08-31 650.00 GEL",
        "Price: 200.00 GEL; Nightly rate by season: 07-01 to 08-31 650.001 GEL",
        "Price: 200.00 GEL; Nightly rate by season: 07-01 to 08-15 40.00 GEL, "
        "08-01 to 08-31 50.00 GEL",
    ],
)
def test_unverifiable_legacy_seasons_never_fall_back_to_base(legacy: str) -> None:
    assert read_archived_price(legacy, KnowledgeItemKind.ROOM_TYPE) is None


def test_archive_can_recover_season_only_rates_across_new_year() -> None:
    result = read_archived_price(
        "Nightly rate by season: 12-20 to 01-10 350.00 GEL (Winter, holidays)",
        KnowledgeItemKind.ROOM_TYPE,
    )
    assert result == OfferPrice(
        currency_code=CurrencyCode("GEL"),
        seasonal_rates=[season("12-20", "01-10", 35000, "Winter, holidays")],
    )


def test_unidentified_old_room_keeps_the_current_tariff_for_the_owner() -> None:
    bed = AssemblyTestbed()
    business = seed_online_shop(bed)
    room = GuestHouse().deluxe.model_copy(
        update={"business_id": business.id, "created_at": bed.wall_clock.now_unix()}
    )
    bed.knowledge_repo.save(room)
    version = bed.assemble(business.id)
    archived = bed.version(business.id, version.id)
    archived.status = AssistantVersionStatus.ARCHIVED
    prices = archived.offer_prices
    assert prices is not None
    prices[room.id] = OfferPrice(
        amount_minor=room.price_minor, currency_code=room.currency_code
    )
    archived.offer_prices = prices
    renamed = room.model_copy(update={"title": KnowledgeTitle("Recently renamed room")})
    bed.knowledge_repo.save(renamed)
    published = archived.model_copy(deep=True)
    published.status = AssistantVersionStatus.PUBLISHED
    publish_offer_prices(bed.knowledge_repo, archived, [published])
    saved = bed.knowledge_repo.get(business.id, room.id)
    assert saved is not None and saved.price_minor is None and not saved.seasonal_rates
    assert saved.draft_price == price_snapshot([room])[room.id]


def test_customer_seasons_cannot_borrow_the_draft_currency() -> None:
    from pydantic import ValidationError

    from app.schemas.dto.pending_offer_price import PendingOfferPriceView

    with pytest.raises(ValidationError):
        PendingOfferPriceView(
            customer_seasonal_rates=[season("07-01", "08-31", 35000, "Summer")]
        )
