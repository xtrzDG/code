from dependency_injector import containers
from dependency_injector.providers import (
    DependenciesContainer,
    Dependency,
    List,
    Singleton,
)

from app.adapters.booking_systems.cal_com_booking_system_adapter import (
    CalComBookingSystemAdapter,
)
from app.clients.cal_com.cal_com_client import CalComClient
from app.containers.adapters.adapters_container import AdaptersContainer
from app.containers.clients import ClientsContainer
from app.containers.integration_guards import (
    guard_booking_system,
    guard_google_calendar_client,
)
from app.containers.notification_factories import build_staff_link_signer
from app.containers.repositories import RepositoriesContainer
from app.containers.time_provider import TimeProviderContainer
from app.containers.transformers import TransformersContainer
from app.containers.utilities import UtilitiesContainer
from app.contracts.operations import GoogleCalendarClientContract
from app.facilitators.calendar.google_calendar_guest_eraser import (
    GoogleCalendarGuestEraser,
)
from app.facilitators.calendar.google_calendar_sync_facilitator import (
    GoogleCalendarSyncFacilitator,
)
from app.facilitators.calendar_sync.booking_conflict_notice_facilitator import (
    BookingConflictNoticeFacilitator,
)
from app.facilitators.calendar_sync.booking_mirrors import BookingMirrors
from app.facilitators.calendar_sync.booking_system_busy_reader import (
    BookingSystemBusyReader,
)
from app.facilitators.calendar_sync.booking_system_write_queue import (
    BookingSystemWriteQueue,
)
from app.facilitators.calendar_sync.busy_time_sync_facilitator import (
    BusyTimeSyncFacilitator,
)
from app.facilitators.calendar_sync.google_busy_reader import GoogleBusyReader
from app.facilitators.calendar_sync.ical_busy_reader import IcalBusyReader
from app.facilitators.jobs.job_queue_facilitator import JobQueueFacilitator
from app.facilitators.notifications.manager_notification_facilitator import (
    ManagerNotificationFacilitator,
)
from app.facilitators.notifications.owner_account_email_facilitator import (
    OwnerAccountEmailFacilitator,
)
from app.facilitators.notifications.staff_alert_facilitator import (
    StaffAlertFacilitator,
)
from app.registries.booking_systems.booking_system_connector_registry import (
    BookingSystemConnectorRegistry,
)
from app.schemas.configurations.app_settings import AppSettings


class CalendarSyncFacilitatorsContainer(containers.DeclarativeContainer):
    """
    The calendars on both sides of a booking: bookings mirrored into the
    business's Google Calendar and written to their resources' booking
    systems (queued), and the busy times of the calendars outside
    the platform that block resources (Google free/busy, iCal feeds, the
    booking systems behind their connector registry: Cal.com), and the
    owner's alert when one of them takes a booked time. A child of
    FacilitatorsContainer, which names its facilitators flat
    (`facilitators.calendar_sync_facilitator`, `facilitators.busy_time_sync`).
    """

    adapters: AdaptersContainer = DependenciesContainer()  # type: ignore[assignment]
    clients: ClientsContainer = DependenciesContainer()  # type: ignore[assignment]
    repositories: RepositoriesContainer = DependenciesContainer()  # type: ignore[assignment]
    time_provider: TimeProviderContainer = DependenciesContainer()  # type: ignore[assignment]
    transformers: TransformersContainer = DependenciesContainer()  # type: ignore[assignment]
    utilities: UtilitiesContainer = DependenciesContainer()  # type: ignore[assignment]
    staff_alerts: Dependency[StaffAlertFacilitator] = Dependency(
        instance_of=StaffAlertFacilitator
    )
    app_settings: Dependency[AppSettings] = Dependency(instance_of=AppSettings)
    manager_notifier: Dependency[ManagerNotificationFacilitator] = Dependency(
        instance_of=ManagerNotificationFacilitator
    )
    # Each owner's account e-mail: the conflict reaches an owner without
    # staff contacts or devices too.
    owner_emails: Singleton[OwnerAccountEmailFacilitator] = Singleton(
        OwnerAccountEmailFacilitator,
        user_repo=repositories.user_repo,
        manager_notifier=manager_notifier,
        link_signer=Singleton(build_staff_link_signer, settings=app_settings),
        text_transformer=transformers.staff_notification_text_transformer,
        cabinet_base_url=app_settings.provided.cabinet_base_url,
        wall_clock=time_provider.microsecond_wall_clock,
    )

    # Google Calendar behind its circuit (REL-04): the mirror, the erasure
    # and the busy times stop waiting on it while it keeps failing.
    google_calendar_client: Singleton[GoogleCalendarClientContract] = Singleton(
        guard_google_calendar_client,
        inner_client=clients.google_calendar_client,
        circuit_breaker=adapters.circuit_breaker,
    )
    google_calendar_mirror: Singleton[GoogleCalendarSyncFacilitator] = Singleton(
        GoogleCalendarSyncFacilitator,
        connection_repo=repositories.calendar_connection_repo,
        event_link_repo=repositories.calendar_event_link_repo,
        business_repo=repositories.business_repo,
        resource_repo=repositories.resource_repo,
        contact_repo=repositories.contact_repo,
        calendar_client=google_calendar_client,
        secret_cipher=adapters.secret_cipher,
        phone_number_parser=utilities.phone_number_parser,
        event_text_transformer=transformers.calendar_event_text_transformer,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    # An erased customer's events in the business's Google Calendar.
    google_calendar_guest_eraser: Singleton[GoogleCalendarGuestEraser] = Singleton(
        GoogleCalendarGuestEraser,
        connection_repo=repositories.calendar_connection_repo,
        event_link_repo=repositories.calendar_event_link_repo,
        calendar_client=google_calendar_client,
        secret_cipher=adapters.secret_cipher,
        mirror=google_calendar_mirror,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    # The bookings' writes to their resources' booking systems, queued.
    booking_system_write_queue: Singleton[BookingSystemWriteQueue] = Singleton(
        BookingSystemWriteQueue,
        link_repo=repositories.resource_calendar_link_repo,
        job_queue=Singleton(
            JobQueueFacilitator,
            job_repo=repositories.queued_job_repo,
            job_wakeup=adapters.job_wakeup,
            unit_of_work=adapters.storage_unit_of_work,
            wall_clock=time_provider.microsecond_wall_clock,
        ),
    )
    # Every mirror of a booking, after each of its changes.
    calendar_sync_facilitator: Singleton[BookingMirrors] = Singleton(
        BookingMirrors,
        mirrors=List(booking_system_write_queue, google_calendar_mirror),
    )
    # The booking systems the platform speaks to, one connector each.
    cal_com_client: Singleton[CalComClient] = Singleton(CalComClient)
    booking_system_connectors: Singleton[BookingSystemConnectorRegistry] = Singleton(
        BookingSystemConnectorRegistry,
        connectors=List(
            Singleton(
                guard_booking_system,  # behind provider:cal_com (REL-04)
                connector=Singleton(CalComBookingSystemAdapter, client=cal_com_client),
                circuit_breaker=adapters.circuit_breaker,
            )
        ),
    )
    # Imported iCal feeds, read through the safe fetcher.
    ical_reader: Singleton[IcalBusyReader] = Singleton(
        IcalBusyReader,
        fetcher=clients.safe_http_fetcher,
        secret_cipher=adapters.secret_cipher,
    )
    # A booked time a calendar outside took since: the owner hears of it.
    booking_conflict_notices: Singleton[BookingConflictNoticeFacilitator] = Singleton(
        BookingConflictNoticeFacilitator,
        business_repo=repositories.business_repo,
        booking_repo=repositories.booking_repo,
        contact_repo=repositories.contact_repo,
        knowledge_item_repo=repositories.knowledge_item_repo,
        staff_alerts=staff_alerts,
        owner_emails=owner_emails,
        notification_transformer=transformers.booking_conflict_notification_transformer,
        brief_transformer=transformers.staff_alert_brief_transformer,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    busy_time_sync: Singleton[BusyTimeSyncFacilitator] = Singleton(
        BusyTimeSyncFacilitator,
        link_repo=repositories.resource_calendar_link_repo,
        busy_times_repo=repositories.calendar_busy_times_repo,
        resource_repo=repositories.resource_repo,
        business_repo=repositories.business_repo,
        business_profile_repo=repositories.business_profile_repo,
        google=Singleton(
            GoogleBusyReader,
            connection_repo=repositories.calendar_connection_repo,
            calendar_client=google_calendar_client,
            secret_cipher=adapters.secret_cipher,
            booking_repo=repositories.booking_repo,
            wall_clock=time_provider.microsecond_wall_clock,
        ),
        ical=ical_reader,
        booking_systems=Singleton(
            BookingSystemBusyReader,
            registry=booking_system_connectors,
            secret_cipher=adapters.secret_cipher,
        ),
        conflict_notices=booking_conflict_notices,
        wall_clock=time_provider.microsecond_wall_clock,
    )
