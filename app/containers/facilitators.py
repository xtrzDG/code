from dependency_injector import containers
from dependency_injector.providers import Container, DependenciesContainer, Singleton

from app.containers.adapters.adapters_container import AdaptersContainer
from app.containers.calendar_sync_facilitators import (
    CalendarSyncFacilitatorsContainer,
)
from app.containers.clients import ClientsContainer
from app.containers.config import ConfigContainer
from app.containers.growth_facilitators import GrowthFacilitatorsContainer
from app.containers.integration_facilitators import IntegrationFacilitatorsContainer
from app.containers.invoicing_facilitators import InvoicingFacilitatorsContainer
from app.containers.live_facilitators import LiveFacilitatorsContainer
from app.containers.notification_factories import build_staff_link_signer
from app.containers.platform_brake_factories import platform_brake_providers
from app.containers.privacy_facilitators import PrivacyFacilitatorsContainer
from app.containers.referral_facilitators import ReferralFacilitatorsContainer
from app.containers.registries import RegistriesContainer
from app.containers.repositories import RepositoriesContainer
from app.containers.sign_in_facilitators import SignInFacilitatorsContainer
from app.containers.time_provider import TimeProviderContainer
from app.containers.transformers import TransformersContainer
from app.containers.utilities import UtilitiesContainer
from app.contracts.observability import JobMonitorFacilitatorContract
from app.facilitators.channels.typing_signal_facilitator import TypingSignalFacilitator
from app.facilitators.claim_check.claim_check_facilitator import ClaimCheckFacilitator
from app.facilitators.jobs.job_queue_facilitator import JobQueueFacilitator
from app.facilitators.notifications.manager_notification_facilitator import (
    ManagerNotificationFacilitator,
)
from app.facilitators.notifications.push_notification_queue_facilitator import (
    PushNotificationQueueFacilitator,
)
from app.facilitators.notifications.push_notification_sender_facilitator import (
    PushNotificationSenderFacilitator,
)
from app.facilitators.notifications.staff_alert_facilitator import (
    StaffAlertFacilitator,
)
from app.facilitators.notifications.staff_delivery_recorder_facilitator import (
    StaffDeliveryRecorderFacilitator,
)
from app.facilitators.notifications.staff_notification_sender_facilitator import (
    StaffNotificationSenderFacilitator,
)
from app.facilitators.observability.job_monitor_factory import (
    build_job_monitor_facilitator,
)
from app.facilitators.observability.sentry_error_reporting_facilitator import (
    SentryErrorReportingFacilitator,
)
from app.facilitators.privacy.export_download_notice_facilitator import (
    ExportDownloadNoticeFacilitator,
)
from app.facilitators.product_events.record_product_event_facilitator import (
    RecordProductEventFacilitator,
)
from app.facilitators.setup.owner_nudge_facilitator import OwnerNudgeFacilitator
from app.facilitators.users.sign_in_notice_facilitator import SignInNoticeFacilitator
from app.facilitators.value.owner_digest_facilitator import OwnerDigestFacilitator
from app.utilities.notifications.staff_link_signer import StaffLinkSigner


class FacilitatorsContainer(containers.DeclarativeContainer):
    adapters: AdaptersContainer = DependenciesContainer()  # type: ignore[assignment]
    clients: ClientsContainer = DependenciesContainer()  # type: ignore[assignment]
    config: ConfigContainer = DependenciesContainer()  # type: ignore[assignment]
    registries: RegistriesContainer = DependenciesContainer()  # type: ignore[assignment]
    repositories: RepositoriesContainer = DependenciesContainer()  # type: ignore[assignment]
    time_provider: TimeProviderContainer = DependenciesContainer()  # type: ignore[assignment]
    transformers: TransformersContainer = DependenciesContainer()  # type: ignore[assignment]
    utilities: UtilitiesContainer = DependenciesContainer()  # type: ignore[assignment]

    # Errors of the API, the worker and the widget (Sentry, else the log); the
    # quality journal of model calls is AdaptersContainer.llm_trace_facilitator.
    error_reporter: Singleton[SentryErrorReportingFacilitator] = Singleton(
        SentryErrorReportingFacilitator,
        dsn=config.app_settings.provided.sentry_dsn,
        environment=config.app_settings.provided.environment,
        release=config.app_settings.provided.release_version,
        traces_sample_rate=config.app_settings.provided.sentry_traces_sample_rate,
    )
    # Check-ins of the periodic jobs (Sentry Crons), with Sentry only.
    job_monitor: Singleton[JobMonitorFacilitatorContract] = Singleton(
        build_job_monitor_facilitator, error_reporter=error_reporter
    )
    # Sign-in codes and the login's abuse protection.
    sign_in: SignInFacilitatorsContainer = Container(  # type: ignore[assignment]
        SignInFacilitatorsContainer, adapters=adapters, clients=clients,
        config=config, time_provider=time_provider, utilities=utilities,
    )  # fmt: skip
    otp_delivery_facilitator = sign_in.otp_delivery_facilitator
    bot_check_facilitator = sign_in.bot_check_facilitator
    login_code_cap_alerts = sign_in.login_code_cap_alerts
    sign_in_code_spray_alerts = sign_in.sign_in_code_spray_alerts
    # Public records and the webhooks' observer of announced changes (1181).
    integrations: IntegrationFacilitatorsContainer = Container(  # type: ignore[assignment]
        IntegrationFacilitatorsContainer, adapters=adapters, repositories=repositories,
        time_provider=time_provider, utilities=utilities,
    )  # fmt: skip
    public_record_reader = integrations.public_record_reader
    # Live updates of cabinets and website chats (ids only).
    live: LiveFacilitatorsContainer = Container(  # type: ignore[assignment]
        LiveFacilitatorsContainer, adapters=adapters, time_provider=time_provider,
        integrations=integrations, config=config,
    )  # fmt: skip
    event_publisher = live.event_publisher
    live_stream_limits = live.live_stream_limits
    live_stream_facilitator = live.live_stream_facilitator
    widget_stream_facilitator = live.widget_stream_facilitator
    # The founder's product analytics: use cases report each step.
    product_events: Singleton[RecordProductEventFacilitator] = Singleton(
        RecordProductEventFacilitator,
        product_event_repo=repositories.product_event_repo,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    # The durable job queue of the background workers.
    job_queue_facilitator: Singleton[JobQueueFacilitator] = Singleton(
        JobQueueFacilitator,
        job_repo=repositories.queued_job_repo,
        job_wakeup=adapters.job_wakeup,
        unit_of_work=adapters.storage_unit_of_work,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    # Staff notifications go through the outbox (Telegram bot, WhatsApp, e-mail,
    # SMS, Web Push); their delivery state is kept per contact and device.
    staff_delivery_recorder: Singleton[StaffDeliveryRecorderFacilitator] = Singleton(
        StaffDeliveryRecorderFacilitator,
        staff_delivery_state_repo=repositories.staff_delivery_state_repo,
        push_subscription_repo=repositories.push_subscription_repo,
    )
    manager_notification_facilitator: Singleton[ManagerNotificationFacilitator] = (
        Singleton(
            ManagerNotificationFacilitator,
            outbound_message_repo=repositories.outbound_message_repo,
            job_queue=job_queue_facilitator,
            app_settings=config.app_settings,
            rate_limits=registries.request_rate_limit_registry,
            delivery_recorder=staff_delivery_recorder,
            wall_clock=time_provider.microsecond_wall_clock,
        )
    )
    staff_notification_sender: Singleton[StaffNotificationSenderFacilitator] = (
        Singleton(
            StaffNotificationSenderFacilitator,
            telegram_client=adapters.platform_bot_client,
            whatsapp_templates=adapters.whatsapp_template_sender,
            app_settings=config.app_settings,
            email_client=adapters.guarded_email_sender,
            sms_client=adapters.guarded_sms_sender,
        )
    )
    push_notification_queue: Singleton[PushNotificationQueueFacilitator] = Singleton(
        PushNotificationQueueFacilitator,
        outbound_message_repo=repositories.outbound_message_repo,
        job_queue=job_queue_facilitator,
        web_push_client=clients.web_push_client,
        rate_limits=registries.request_rate_limit_registry,
        delivery_recorder=staff_delivery_recorder,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    push_notification_sender: Singleton[PushNotificationSenderFacilitator] = Singleton(
        PushNotificationSenderFacilitator,
        push_subscription_repo=repositories.push_subscription_repo,
        web_push_client=clients.web_push_client,
    )
    # The platform's brakes and the spend guard's gauge (1230), one per process.
    platform_spend_gauge, platform_brakes = platform_brake_providers(
        config, repositories, utilities
    )
    # Signed, expiring links of notifications (key from ENCRYPTION_KEY).
    staff_link_signer: Singleton[StaffLinkSigner] = Singleton(
        build_staff_link_signer, settings=config.app_settings
    )
    # Handoffs, requests, bookings to each contact and device (quiet hours).
    staff_alert_facilitator: Singleton[StaffAlertFacilitator] = Singleton(
        StaffAlertFacilitator,
        manager_notifier=manager_notification_facilitator,
        push_queue=push_notification_queue,
        push_subscription_repo=repositories.push_subscription_repo,
        brand_repo=repositories.brand_repo,
        notification_preferences_repo=repositories.notification_preferences_repo,
        link_signer=staff_link_signer,
        text_transformer=transformers.staff_notification_text_transformer,
        app_settings=config.app_settings,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    # Owners' digests and monthly reports: e-mail, devices, once per recipient.
    owner_digest_facilitator: Singleton[OwnerDigestFacilitator] = Singleton(
        OwnerDigestFacilitator,
        user_repo=repositories.user_repo,
        digest_preferences_repo=repositories.digest_preferences_repo,
        push_subscription_repo=repositories.push_subscription_repo,
        notification_preferences_repo=repositories.notification_preferences_repo,
        manager_notifier=manager_notification_facilitator,
        push_queue=push_notification_queue,
        link_signer=staff_link_signer,
        text_transformer=transformers.value_digest_text_transformer,
        app_settings=config.app_settings,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    sign_in_notice_facilitator: Singleton[SignInNoticeFacilitator] = Singleton(
        SignInNoticeFacilitator,
        user_repo=repositories.user_repo,
        business_repo=repositories.business_repo,
        staff_alerts=staff_alert_facilitator,
        manager_notifier=manager_notification_facilitator,
        text_transformer=transformers.staff_notification_text_transformer,
        link_signer=staff_link_signer,
        localized_text_resolver=utilities.localized_text_resolver,
        app_settings=config.app_settings,
        wall_clock=time_provider.microsecond_wall_clock,
        ip_countries=adapters.ip_country_lookup,
        storage_scope=utilities.storage_scope,
    )
    # A download of a full export: every owner's devices and e-mail or SMS.
    export_download_notice_facilitator: Singleton[ExportDownloadNoticeFacilitator] = (
        Singleton(
            ExportDownloadNoticeFacilitator,
            user_repo=repositories.user_repo,
            staff_alerts=staff_alert_facilitator,
            manager_notifier=manager_notification_facilitator,
            text_transformer=transformers.staff_notification_text_transformer,
            link_signer=staff_link_signer,
            localized_text_resolver=utilities.localized_text_resolver,
            app_settings=config.app_settings,
            wall_clock=time_provider.microsecond_wall_clock,
        )
    )
    # Activation nudges: e-mail, Telegram, devices, once per nudge and recipient.
    owner_nudge_facilitator: Singleton[OwnerNudgeFacilitator] = Singleton(
        OwnerNudgeFacilitator,
        user_repo=repositories.user_repo,
        push_subscription_repo=repositories.push_subscription_repo,
        notification_preferences_repo=repositories.notification_preferences_repo,
        manager_notifier=manager_notification_facilitator,
        push_queue=push_notification_queue,
        link_signer=staff_link_signer,
        localized_text_resolver=utilities.localized_text_resolver,
        app_settings=config.app_settings,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    # Data-subject rights: the suppression list, the sub-processors' copies.
    privacy: PrivacyFacilitatorsContainer = Container(  # type: ignore[assignment]
        PrivacyFacilitatorsContainer, adapters=adapters, config=config,
        repositories=repositories, job_queue=job_queue_facilitator,
    )  # fmt: skip
    suppression_list = privacy.suppression_list
    processor_erasure = privacy.processor_erasure
    # The waitlist's held and freed places, campaign bookings (1151), deposits.
    growth: GrowthFacilitatorsContainer = Container(  # type: ignore[assignment]
        GrowthFacilitatorsContainer, repositories=repositories, utilities=utilities,
        job_queue=job_queue_facilitator, staff_alerts=staff_alert_facilitator,
    )  # fmt: skip
    growth_bookings = growth.growth_bookings
    deposit_settlement = growth.deposit_settlement
    # The reply guard's claim check: a cheap verifier (LLM_VERIFIER_MODEL_ID).
    claim_check: Singleton[ClaimCheckFacilitator] = Singleton(
        ClaimCheckFacilitator,
        llm_adapter=adapters.chat_llm_adapter,
        verifier_model_id=config.app_settings.provided.reply_safety.llm_verifier_model_id,
    )
    # "typing…" while a reply is written (Telegram, WhatsApp, Meta pages).
    typing_signals: Singleton[TypingSignalFacilitator] = Singleton(
        TypingSignalFacilitator,
        channel_repo=repositories.channel_repo,
        secret_cipher=adapters.secret_cipher,
        telegram_adapter=adapters.telegram_channel_adapter,
        whatsapp_adapter=adapters.whatsapp_channel_adapter,
        messenger_adapter=adapters.messenger_channel_adapter,
        instagram_adapter=adapters.instagram_channel_adapter,
    )
    # Bookings mirrored to Google Calendar; outside calendars' busy times.
    calendars: CalendarSyncFacilitatorsContainer = Container(  # type: ignore[assignment]
        CalendarSyncFacilitatorsContainer, staff_alerts=staff_alert_facilitator,
        manager_notifier=manager_notification_facilitator, repositories=repositories,
        app_settings=config.app_settings, time_provider=time_provider, clients=clients,
        transformers=transformers, utilities=utilities, adapters=adapters,
    )  # fmt: skip
    calendar_sync_facilitator = calendars.calendar_sync_facilitator
    calendar_guest_eraser = calendars.google_calendar_guest_eraser
    busy_time_sync = calendars.busy_time_sync
    booking_system_connectors = calendars.booking_system_connectors
    # Invoice numbers, VAT and the invoice and receipt PDFs (1114).
    invoicing: InvoicingFacilitatorsContainer = Container(  # type: ignore[assignment]
        InvoicingFacilitatorsContainer, adapters=adapters, config=config,
        registries=registries, repositories=repositories,
        time_provider=time_provider, transformers=transformers,
    )  # fmt: skip
    invoice_issuing_facilitator = invoicing.invoice_issuing_facilitator
    billing_document_facilitator = invoicing.billing_document_facilitator
    billing_email_attachments = invoicing.billing_email_attachments_facilitator
    # Referrals (1150): "Powered by" and invitation links, attribution, earnings.
    referrals: ReferralFacilitatorsContainer = Container(  # type: ignore[assignment]
        ReferralFacilitatorsContainer, config=config, registries=registries,
        repositories=repositories, time_provider=time_provider, utilities=utilities,
    )  # fmt: skip
    referral_links = referrals.referral_links
    referral_attribution = referrals.referral_attribution
    referral_earnings = referrals.referral_earnings
