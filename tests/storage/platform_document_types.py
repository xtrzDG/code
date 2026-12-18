"""
The document types that belong to the platform rather than to one
business: their collections are PLATFORM-isolated (no `business_id`
column of their own), every other catalog collection is TENANT.
"""

from base_pydantic_schemas import PersistentDocument

from app.schemas.domain import help_progress, platform_status
from app.schemas.domain.audit_chain import (
    AuditChainCheckpointDocument,
    AuditChainHeadDocument,
    AuditChainStatusDocument,
)
from app.schemas.domain.billing_profiles import InvoiceCounterDocument
from app.schemas.domain.brands import BrandDocument, BrandKnowledgeItemDocument
from app.schemas.domain.business_closures import BusinessDeletionDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.campaign_visits import CampaignVisitDocument
from app.schemas.domain.client_health_changes import AdminDigestStateDocument
from app.schemas.domain.compliance import AuditLogEntryDocument
from app.schemas.domain.conversations import LlmTurnDocument
from app.schemas.domain.data_tasks import DataTaskStateDocument
from app.schemas.domain.exchange_rates import ExchangeRateDocument
from app.schemas.domain.feature_flags import FeatureFlagDocument
from app.schemas.domain.idempotency_keys import IdempotencyKeyDocument
from app.schemas.domain.inbound_events import InboundEventDocument
from app.schemas.domain.incidents import IncidentDocument
from app.schemas.domain.jobs import (
    PeriodicJobRunDocument,
    QueuedJobDocument,
    WorkerHeartbeatDocument,
)
from app.schemas.domain.key_rotations import KeyRotationDocument
from app.schemas.domain.legal import SubprocessorAnnouncementDocument
from app.schemas.domain.maintenance_runs import MaintenanceRunDocument
from app.schemas.domain.mfa import (
    MfaChallengeDocument,
    RecoveryCodeDocument,
    TotpFactorDocument,
)
from app.schemas.domain.niche_texts import (
    NicheTextDraftDocument,
    NicheTextReleaseDocument,
)
from app.schemas.domain.partners import PartnerDocument
from app.schemas.domain.passkeys import PasskeyChallengeDocument, PasskeyDocument
from app.schemas.domain.payment_reconciliations import PaymentReconciliationDocument
from app.schemas.domain.periodic_job_heartbeats import PeriodicJobHeartbeatDocument
from app.schemas.domain.phone_number_purchase_intents import (
    PhoneNumberPurchaseIntentDocument,
)
from app.schemas.domain.platform_admins import PlatformAdminDocument
from app.schemas.domain.platform_alerts import PlatformAlertStateDocument
from app.schemas.domain.platform_monitors import PlatformMonitorDocument
from app.schemas.domain.platform_pauses import PlatformPauseDocument
from app.schemas.domain.product_events import ProductEventDocument
from app.schemas.domain.referrals import ReferralCodeDocument, ReferralDocument
from app.schemas.domain.service_levels import (
    ServiceLevelHourDocument,
    ServiceLevelSlotDocument,
)
from app.schemas.domain.users import (
    OtpChallengeDocument,
    UserDocument,
    UserSessionDocument,
)
from app.schemas.domain.web_vitals import WebVitalSampleDocument

PLATFORM_DOCUMENT_TYPES: frozenset[type[PersistentDocument]] = frozenset(
    {
        UserDocument,
        AdminDigestStateDocument,
        OtpChallengeDocument,
        UserSessionDocument,
        BusinessDocument,
        AuditLogEntryDocument,
        # The platform's own chain names no business (1193).
        AuditChainCheckpointDocument,
        AuditChainHeadDocument,
        AuditChainStatusDocument,
        LlmTurnDocument,
        QueuedJobDocument,
        PeriodicJobRunDocument,
        WorkerHeartbeatDocument,
        # Staff-bot updates and finished-call reports arrive before their
        # business is known.
        InboundEventDocument,
        # A re-encryption run covers every business at once.
        KeyRotationDocument,
        # Published exchange rates are the same for every business.
        ExchangeRateDocument,
        # Growth analytics: a sign-in names no business, and the metrics
        # read every business's steps.
        ProductEventDocument,
        WebVitalSampleDocument,
        # Campaign visits of the public site name no business (1268).
        CampaignVisitDocument,
        # Two-factor sign-in belongs to a person, whatever businesses they
        # work for.
        TotpFactorDocument,
        RecoveryCodeDocument,
        MfaChallengeDocument,
        # Passkeys are a person's second factor too (1201).
        PasskeyDocument,
        PasskeyChallengeDocument,
        # The platform's own operations: alerts, backups, incidents (an
        # incident names the businesses it affected, it belongs to none).
        PlatformAlertStateDocument,
        PlatformMonitorDocument,
        MaintenanceRunDocument,
        IncidentDocument,
        # The platform admin team belongs to the platform (1103).
        PlatformAdminDocument,
        PhoneNumberPurchaseIntentDocument,
        # The status page belongs to the platform, help progress to a person.
        platform_status.PlatformAnnouncementDocument,
        platform_status.PlatformStatusDayDocument,
        help_progress.HelpProgressDocument,
        InvoiceCounterDocument,  # One invoice series for every business (1114).
        # The referral program (1150): partners, codes and referrals are read
        # across businesses (a partner's portal, a sign-up's code).
        PartnerDocument,
        ReferralCodeDocument,
        ReferralDocument,
        # A sub-processor change is announced to every business at once (1124).
        SubprocessorAnnouncementDocument,
        # The post-deploy data tasks walk every business's rows at once.
        DataTaskStateDocument,
        # The service level indicators count every business together (1163).
        ServiceLevelSlotDocument,
        ServiceLevelHourDocument,
        # Idempotency keys belong to a signed-in user, not a business (1174).
        IdempotencyKeyDocument,
        # A brand spans its locations (1192): its team and shared knowledge.
        BrandDocument,
        BrandKnowledgeItemDocument,
        # The deletion ledger outlives the business it records (1220).
        BusinessDeletionDocument,
        # The niche templates' texts are the same for every business (1221).
        NicheTextDraftDocument,
        NicheTextReleaseDocument,
        # The platform's brakes and watchers (1230): the global pause, the
        # periodic jobs' heartbeats, the daily payment reconciliation (its
        # mismatches name businesses; the result belongs to none).
        PlatformPauseDocument,
        PeriodicJobHeartbeatDocument,
        PaymentReconciliationDocument,
        # The feature flags of staged rollouts (1260): a flag names
        # businesses only in its lists.
        FeatureFlagDocument,
    }
)
