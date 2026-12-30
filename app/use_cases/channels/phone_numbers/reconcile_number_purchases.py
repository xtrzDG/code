"""Return carrier purchases that never became a rental, under the buyer's line lock."""

import logging

from typed_time_provider import Microseconds, WallClock

from app.contracts.phone_number_purchase_intents import (
    PhoneNumberPurchaseIntentRepoContract,
)
from app.contracts.phone_numbers import (
    PhoneLineLockRegistryContract,
    PhoneNumberProvisionerAdapterContract,
    PhoneNumberRepoContract,
)
from app.contracts.repositories.business_repositories import ChannelRepoContract
from app.schemas.constants.channels import ChannelKind
from app.schemas.domain.phone_number_purchase_intents import (
    PhoneNumberPurchaseIntentDocument,
)
from app.schemas.dto.phone_numbers.provisioning import PhoneNumberRelease
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.channels.strings import ChannelExternalId
from app.schemas.typings.storage.constrained_integers import DocumentQueryLimit
from app.use_cases.channels.phone_numbers.purchase_receipt import carrier_purchase

logger = logging.getLogger(__name__)


class ReconcileNumberPurchases:
    def __init__(
        self,
        intents: PhoneNumberPurchaseIntentRepoContract,
        numbers: PhoneNumberRepoContract,
        channels: ChannelRepoContract,
        provisioner: PhoneNumberProvisionerAdapterContract,
        line_lock: PhoneLineLockRegistryContract,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._intents = intents
        self._numbers = numbers
        self._channels = channels
        self._provisioner = provisioner
        self._line_lock = line_lock
        self._wall_clock = wall_clock

    def run(self, limit: DocumentQueryLimit) -> int:
        processed = 0
        page = self._intents.page(None, limit)
        while page:
            # Fetch the next page before discarding the row that anchors its cursor.
            following = (
                self._intents.page(page[-1].id, limit) if len(page) == limit else []
            )
            for intent in page:
                try:
                    with (
                        self._line_lock.lock_for(intent.renting_business_id),
                        self._line_lock.lock_number(
                            carrier_purchase(intent).phone_number
                        ),
                    ):
                        current = self._intents.get(intent.id)
                        if current is not None:
                            processed += int(self._reconcile(current))
                except ExternalServiceError as error:
                    logger.warning(
                        "Carrier receipt %s awaits reconciliation: %s", intent.id, error
                    )
            page = following
        return processed

    def _reconcile(self, intent: PhoneNumberPurchaseIntentDocument) -> bool:
        if self._numbers.get(intent.renting_business_id, intent.id) is not None:
            # The rental write committed, possibly without an acknowledgement.
            self._intents.discard(intent.id)
            return True
        if self._numbers.find_holder(intent.phone_number) is not None or (
            self._channels.find_by_external_id(
                ChannelKind.PHONE, ChannelExternalId(str(intent.phone_number))
            )
            is not None
        ):
            return False

        if self._provisioner.carrier_account() != intent.carrier_account_sid:
            # "Not found" from a different account cannot acknowledge this return.
            logger.warning("Carrier receipt %s needs its original account", intent.id)
            return False

        sid = intent.releasing_sid
        if sid is None:
            sid = self._provisioner.find_purchase(carrier_purchase(intent))
            if sid is None:
                # A timed-out POST may become visible later. No purchase is proved.
                return False
            self._intents.save(
                intent.model_copy(
                    update={
                        "releasing_sid": sid,
                        "updated_at": self._wall_clock.now_unix(),
                    }
                )
            )

        self._provisioner.release_number(PhoneNumberRelease(provider_number_id=sid))
        self._intents.discard(intent.id)
        return True
