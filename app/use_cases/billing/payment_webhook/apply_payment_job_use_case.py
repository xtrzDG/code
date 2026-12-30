import logging

from typed_time_provider import Microseconds, WallClock

from app.contracts.analytics import OutreachNoticeFacilitatorContract
from app.contracts.repositories.billing_repositories import InvoiceRepoContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.secret_cipher import SecretCipherAdapterContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.billing import InvoiceStatus
from app.schemas.constants.payments import PaymentStatus, PaymentWebhookOutcome
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.jobs import QueuedJobInput
from app.schemas.dto.outreach_notices import PaymentNotice
from app.schemas.dto.payment_modes import PaymentLiveModes
from app.schemas.dto.payments import (
    PaymentNotification,
    PaymentWebhookReceipt,
    VerifiedPaymentEvent,
)
from app.schemas.exceptions.base_exception import ApplicationError
from app.schemas.typings.billing.booleans import IsLiveMode
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.use_cases.billing.payment_webhook.payment_notification_jobs import (
    decode_payment_notification,
)

logger: logging.Logger = logging.getLogger(__name__)
# Outcomes of an approved payment whose money arrived (some of it may be owed back).
MONEY_RECEIVED: frozenset[PaymentWebhookOutcome] = frozenset(
    {PaymentWebhookOutcome.APPLIED, PaymentWebhookOutcome.REFUND_DUE}
)


class ApplyPaymentJobUseCase(UseCaseContract[QueuedJobInput, PaymentWebhookReceipt]):
    """
    Queued job `apply_payment_notification` (API-03): the verified event a
    payment webhook queued, opened with the platform's key ring (only the
    webhook seals one, after checking the provider's signature) and applied
    (`ApplyPaymentEventUseCase`) in the storage scope of its business. A
    provider that cannot confirm the payment yet, or cannot be asked, makes
    the job raise, and the queue tries again with backoff; a repeated run
    applies nothing twice (the order's notification keys).

    An approved payment that this run applied then marks the invoices it
    paid with the provider's mode (live or test, from the platform's
    credentials of that provider: a notification verified with them is of
    their mode) and tells the platform team (`announce_payment`). Neither
    can fail the payment: an error there is logged.
    """

    def __init__(
        self,
        apply_payment_event: UseCaseContract[
            VerifiedPaymentEvent, PaymentWebhookReceipt
        ],
        secret_cipher: SecretCipherAdapterContract,
        invoice_repo: InvoiceRepoContract,
        business_repo: BusinessRepoContract,
        outreach_notices: OutreachNoticeFacilitatorContract,
        live_modes: PaymentLiveModes,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._apply_payment_event: UseCaseContract[
            VerifiedPaymentEvent, PaymentWebhookReceipt
        ] = apply_payment_event
        self._secret_cipher: SecretCipherAdapterContract = secret_cipher
        self._invoice_repo: InvoiceRepoContract = invoice_repo
        self._business_repo: BusinessRepoContract = business_repo
        self._outreach_notices: OutreachNoticeFacilitatorContract = outreach_notices
        self._live_modes: PaymentLiveModes = live_modes
        self._wall_clock: WallClock[Microseconds] = wall_clock

    def run(self, input_data: QueuedJobInput) -> PaymentWebhookReceipt:
        _, event = decode_payment_notification(input_data.payload, self._secret_cipher)
        receipt: PaymentWebhookReceipt = self._apply_payment_event.run(event)
        payment: PaymentNotification | None = event.payment
        if (
            payment is not None
            and payment.status is PaymentStatus.APPROVED
            and receipt.outcome in MONEY_RECEIVED
            and input_data.business_id is not None
        ):
            self._record_received(input_data.business_id, payment)

        return receipt

    def _record_received(
        self, business_id: BusinessId, payment: PaymentNotification
    ) -> None:
        is_live_mode: IsLiveMode | None = self._live_modes.of(payment.provider)
        business: BusinessDocument | None = None
        try:
            self._mark_mode(business_id, payment, is_live_mode)
            business = self._business_repo.get(business_id)
        except ApplicationError:
            logger.exception("The paid invoices of %s kept no mode.", business_id)

        self._outreach_notices.announce_payment(
            PaymentNotice(
                business_id=business_id,
                business_name=None if business is None else business.name,
                amount=payment.amount,
                provider=payment.provider,
                is_live_mode=is_live_mode,
            )
        )

    def _mark_mode(
        self,
        business_id: BusinessId,
        payment: PaymentNotification,
        is_live_mode: IsLiveMode | None,
    ) -> None:
        """The paid invoices that carry this payment get its mode (once)."""

        if is_live_mode is None or payment.payment_reference is None:
            return

        now: Microseconds = self._wall_clock.now_unix()
        for invoice in self._invoice_repo.list_by_business(business_id):
            if (
                invoice.provider_reference == payment.payment_reference
                and invoice.status is InvoiceStatus.PAID
                and invoice.is_live_mode is None
            ):
                invoice.is_live_mode = is_live_mode
                invoice.updated_at = now
                self._invoice_repo.save(invoice)
