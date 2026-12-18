from dependency_injector import containers
from dependency_injector.providers import DependenciesContainer, Factory

from app.containers.adapters.adapters_container import AdaptersContainer
from app.containers.config import ConfigContainer
from app.containers.container_edges import composed_container_edge
from app.containers.facilitators import FacilitatorsContainer
from app.containers.registries import RegistriesContainer
from app.containers.repositories import RepositoriesContainer
from app.containers.time_provider import TimeProviderContainer
from app.containers.transformers import TransformersContainer
from app.containers.use_cases.booking_confirmation_providers import (
    booking_confirmation_use_case,
)
from app.containers.use_cases.health_note_guards import health_note_guarded
from app.containers.utilities import UtilitiesContainer
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.dto.booking_manage import (
    BookingConfirmationReceipt,
    BookingConfirmationRequest,
)
from app.schemas.dto.bookings import (
    AvailabilityQuery,
    AvailabilityResult,
    BookingResult,
    BookingView,
    CancelBookingCommand,
    CreateBookingCommand,
    RescheduleBookingCommand,
)
from app.schemas.dto.customer_bookings import CustomerBookingList, CustomerBookingsQuery
from app.schemas.dto.jobs import JobReport, JobTick
from app.schemas.dto.operations.bookings import (
    BookingPage,
    ListBookingsQuery,
    ManualBookingCommand,
    RevertBookingStatusCommand,
    UpdateBookingCommand,
)
from app.use_cases.bookings.booking_status_transition import BookingStatusTransition
from app.use_cases.bookings.cancel_booking_use_case import CancelBookingUseCase
from app.use_cases.bookings.check_availability_use_case import CheckAvailabilityUseCase
from app.use_cases.bookings.create_booking_use_case import CreateBookingUseCase
from app.use_cases.bookings.guest_booking import GuestBookingReader
from app.use_cases.bookings.list_bookings_use_case import ListBookingsUseCase
from app.use_cases.bookings.list_customer_bookings_use_case import (
    ListCustomerBookingsUseCase,
)
from app.use_cases.bookings.manual_booking.create_manual_booking_use_case import (
    CreateManualBookingUseCase,
)
from app.use_cases.bookings.reminders.send_booking_reminders_use_case import (
    SendBookingRemindersUseCase,
)
from app.use_cases.bookings.reschedule_booking_use_case import RescheduleBookingUseCase
from app.use_cases.bookings.revert_booking_status_use_case import (
    RevertBookingStatusUseCase,
)
from app.use_cases.bookings.update_booking_use_case import UpdateBookingUseCase


class BookingUseCasesContainer(containers.DeclarativeContainer):
    """
    Bookings by the assistant and by staff, and their reminders (one lock).
    """

    adapters: AdaptersContainer = composed_container_edge(AdaptersContainer)  # type: ignore[assignment]
    config: ConfigContainer = DependenciesContainer()  # type: ignore[assignment]
    facilitators: FacilitatorsContainer = DependenciesContainer()  # type: ignore[assignment]
    registries: RegistriesContainer = DependenciesContainer()  # type: ignore[assignment]
    repositories: RepositoriesContainer = DependenciesContainer()  # type: ignore[assignment]
    time_provider: TimeProviderContainer = DependenciesContainer()  # type: ignore[assignment]
    transformers: TransformersContainer = DependenciesContainer()  # type: ignore[assignment]
    utilities: UtilitiesContainer = DependenciesContainer()  # type: ignore[assignment]

    check_availability_use_case: Factory[
        UseCaseContract[AvailabilityQuery, AvailabilityResult]
    ] = Factory(
        CheckAvailabilityUseCase,
        business_repo=repositories.business_repo,
        business_profile_repo=repositories.business_profile_repo,
        resource_repo=repositories.resource_repo,
        schedule_exception_repo=repositories.schedule_exception_repo,
        booking_repo=repositories.booking_repo,
        knowledge_item_repo=repositories.knowledge_item_repo,
        growth=facilitators.growth_bookings,
        busy_times_repo=repositories.calendar_busy_times_repo,
        busy_time_sync=facilitators.busy_time_sync,
        wall_clock=time_provider.microsecond_wall_clock,
        read_session=adapters.storage_read_session,
    )
    create_booking_use_case: Factory[
        UseCaseContract[CreateBookingCommand, BookingResult]
    ] = Factory(
        CreateBookingUseCase,
        business_repo=repositories.business_repo,
        business_profile_repo=repositories.business_profile_repo,
        resource_repo=repositories.resource_repo,
        schedule_exception_repo=repositories.schedule_exception_repo,
        booking_repo=repositories.booking_repo,
        knowledge_item_repo=repositories.knowledge_item_repo,
        contact_repo=repositories.contact_repo,
        audit_log_repo=repositories.audit_log_repo,
        lock_registry=registries.business_lock_registry,
        phone_number_parser=utilities.phone_number_parser,
        confirmation_transformer=transformers.booking_confirmation_transformer,
        staff_notification_transformer=transformers.new_booking_notification_transformer,
        staff_brief_transformer=transformers.staff_alert_brief_transformer,
        staff_alerts=facilitators.staff_alert_facilitator,
        calendar_sync=facilitators.calendar_sync_facilitator,
        live_events=facilitators.event_publisher,
        growth=facilitators.growth_bookings,
        busy_times_repo=repositories.calendar_busy_times_repo,
        busy_time_sync=facilitators.busy_time_sync,
        rate_limits=registries.request_rate_limit_registry,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    # health_note_guarded: health notes answered to owner and staff (PRIV-10).
    cancel_booking_use_case: Factory[
        UseCaseContract[CancelBookingCommand, BookingResult]
    ] = health_note_guarded(
        Factory(
            CancelBookingUseCase,
            business_repo=repositories.business_repo,
            business_profile_repo=repositories.business_profile_repo,
            resource_repo=repositories.resource_repo,
            schedule_exception_repo=repositories.schedule_exception_repo,
            booking_repo=repositories.booking_repo,
            contact_repo=repositories.contact_repo,
            lock_registry=registries.business_lock_registry,
            phone_number_parser=utilities.phone_number_parser,
            confirmation_transformer=transformers.cancellation_confirmation_transformer,
            staff_notification_transformer=transformers.booking_cancelled_notification_transformer,
            staff_brief_transformer=transformers.staff_alert_brief_transformer,
            staff_alerts=facilitators.staff_alert_facilitator,
            calendar_sync=facilitators.calendar_sync_facilitator,
            live_events=facilitators.event_publisher,
            growth=facilitators.growth_bookings,
            wall_clock=time_provider.microsecond_wall_clock,
        ),
        repositories,
    )
    reschedule_booking_use_case: Factory[
        UseCaseContract[RescheduleBookingCommand, BookingResult]
    ] = health_note_guarded(
        Factory(
            RescheduleBookingUseCase,
            business_repo=repositories.business_repo,
            business_profile_repo=repositories.business_profile_repo,
            resource_repo=repositories.resource_repo,
            schedule_exception_repo=repositories.schedule_exception_repo,
            booking_repo=repositories.booking_repo,
            knowledge_item_repo=repositories.knowledge_item_repo,
            contact_repo=repositories.contact_repo,
            lock_registry=registries.business_lock_registry,
            phone_number_parser=utilities.phone_number_parser,
            confirmation_transformer=transformers.reschedule_confirmation_transformer,
            staff_notification_transformer=transformers.booking_moved_notification_transformer,
            staff_brief_transformer=transformers.staff_alert_brief_transformer,
            staff_alerts=facilitators.staff_alert_facilitator,
            calendar_sync=facilitators.calendar_sync_facilitator,
            live_events=facilitators.event_publisher,
            growth=facilitators.growth_bookings,
            busy_times_repo=repositories.calendar_busy_times_repo,
            busy_time_sync=facilitators.busy_time_sync,
            wall_clock=time_provider.microsecond_wall_clock,
        ),
        repositories,
    )
    # The customer's own bookings to come (model tool list_my_bookings).
    list_customer_bookings_use_case: Factory[
        UseCaseContract[CustomerBookingsQuery, CustomerBookingList]
    ] = Factory(
        ListCustomerBookingsUseCase,
        business_repo=repositories.business_repo,
        contact_repo=repositories.contact_repo,
        booking_repo=repositories.booking_repo,
        resource_repo=repositories.resource_repo,
        knowledge_item_repo=repositories.knowledge_item_repo,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    list_bookings_use_case: Factory[UseCaseContract[ListBookingsQuery, BookingPage]] = (
        Factory(
            ListBookingsUseCase,
            business_repo=repositories.business_repo,
            booking_repo=repositories.booking_repo,
            resource_repo=repositories.resource_repo,
            knowledge_item_repo=repositories.knowledge_item_repo,
            contact_repo=repositories.contact_repo,
            audit_log_repo=repositories.audit_log_repo,
            wall_clock=time_provider.microsecond_wall_clock,
            brand_repo=repositories.brand_repo,
        )
    )
    create_manual_booking_use_case: Factory[
        UseCaseContract[ManualBookingCommand, BookingResult]
    ] = Factory(
        CreateManualBookingUseCase,
        business_repo=repositories.business_repo,
        business_profile_repo=repositories.business_profile_repo,
        resource_repo=repositories.resource_repo,
        schedule_exception_repo=repositories.schedule_exception_repo,
        booking_repo=repositories.booking_repo,
        knowledge_item_repo=repositories.knowledge_item_repo,
        contact_repo=repositories.contact_repo,
        conversation_repo=repositories.conversation_repo,
        audit_log_repo=repositories.audit_log_repo,
        lock_registry=registries.business_lock_registry,
        phone_number_parser=utilities.phone_number_parser,
        confirmation_transformer=transformers.booking_confirmation_transformer,
        calendar_sync=facilitators.calendar_sync_facilitator,
        live_events=facilitators.event_publisher,
        growth=facilitators.growth_bookings,
        busy_times_repo=repositories.calendar_busy_times_repo,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    # Staff changes of a booking and their Undo share one transition.
    booking_status_transition: Factory[BookingStatusTransition] = Factory(
        BookingStatusTransition,
        business_repo=repositories.business_repo,
        business_profile_repo=repositories.business_profile_repo,
        resource_repo=repositories.resource_repo,
        schedule_exception_repo=repositories.schedule_exception_repo,
        booking_repo=repositories.booking_repo,
        contact_repo=repositories.contact_repo,
        audit_log_repo=repositories.audit_log_repo,
        lock_registry=registries.business_lock_registry,
        calendar_sync=facilitators.calendar_sync_facilitator,
        live_events=facilitators.event_publisher,
        growth=facilitators.growth_bookings,
        busy_times_repo=repositories.calendar_busy_times_repo,
        wall_clock=time_provider.microsecond_wall_clock,
    )
    update_booking_use_case: Factory[
        UseCaseContract[UpdateBookingCommand, BookingView]
    ] = health_note_guarded(
        Factory(
            UpdateBookingUseCase,
            transition=booking_status_transition,
            contact_repo=repositories.contact_repo,
            audit_log_repo=repositories.audit_log_repo,
            brand_repo=repositories.brand_repo,
        ),
        repositories,
    )
    revert_booking_status_use_case: Factory[
        UseCaseContract[RevertBookingStatusCommand, BookingView]
    ] = health_note_guarded(
        Factory(RevertBookingStatusUseCase, transition=booking_status_transition),
        repositories,
    )
    send_booking_reminders_use_case: Factory[UseCaseContract[JobTick, JobReport]] = (
        Factory(
            SendBookingRemindersUseCase,
            business_repo=repositories.business_repo,
            business_profile_repo=repositories.business_profile_repo,
            booking_repo=repositories.booking_repo,
            resource_repo=repositories.resource_repo,
            contact_repo=repositories.contact_repo,
            conversation_repo=repositories.conversation_repo,
            message_repo=repositories.message_repo,
            channel_repo=repositories.channel_repo,
            outbound_message_repo=repositories.outbound_message_repo,
            job_queue=facilitators.job_queue_facilitator,
            reminder_transformer=transformers.booking_reminder_transformer,
            reminder_template_transformer=(
                transformers.booking_reminder_template_transformer
            ),
            wall_clock=time_provider.microsecond_wall_clock,
            rate_limits=registries.request_rate_limit_registry,
            suppression_list=facilitators.suppression_list,
            whatsapp_reminder_template=(
                config.app_settings.provided.whatsapp_reminder_template_name
            ),
            unit_of_work=adapters.storage_unit_of_work,
        )
    )
    # A booking as its guest is told about it (confirmation and manage page).
    guest_booking_reader: Factory[GuestBookingReader] = Factory(
        GuestBookingReader,
        business_repo=repositories.business_repo,
        business_profile_repo=repositories.business_profile_repo,
        booking_repo=repositories.booking_repo,
        resource_repo=repositories.resource_repo,
        knowledge_item_repo=repositories.knowledge_item_repo,
    )
    # The guest's written confirmation after the assistant books or moves.
    send_booking_confirmation_use_case: Factory[
        UseCaseContract[BookingConfirmationRequest, BookingConfirmationReceipt]
    ] = booking_confirmation_use_case(
        guest_booking_reader,
        repositories,
        facilitators,
        adapters,
        time_provider,
        config,
        utilities,
    )
