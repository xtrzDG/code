"""The post-call webhook stores each call outcome, bills it and confirms bookings."""

from typed_time_provider import Microseconds

from app.schemas.constants.billing import UsageKind
from app.schemas.constants.bookings import BookingStatus, LeadType
from app.schemas.constants.channels import ChannelKind
from app.schemas.constants.deliveries import (
    DeliveryFailureReason,
    OutboundMessageKind,
    OutboundMessageStatus,
)
from app.schemas.constants.handoffs import HandoffReason
from app.schemas.domain.bookings import LeadDocument
from app.schemas.domain.handoffs import HandoffDocument
from app.schemas.typings.bookings.strings import LeadDetails
from app.schemas.typings.handoffs.strings import HandoffSummary
from tests.calls.call_steps import save_call_settings
from tests.channels.channels_payloads import telegram_ok
from tests.channels.channels_settings import TELEGRAM_BOT_TOKEN
from tests.channels.post_call_steps import (
    add_booking,
    post_call,
    post_call_payload,
    process_call,
    queued_call_messages,
    stored_calls,
)
from tests.channels.voice_setup import ASSISTANT_LINE, CALLER, build_voice_setup


class TestPostCallWebhook:
    def test_booking_call_is_stored_billed_and_confirmed(self) -> None:
        setup = build_voice_setup()
        setup.testbed.add_channel(
            setup.business.id,
            ChannelKind.TELEGRAM,
            "funicular_vr_bot",
            TELEGRAM_BOT_TOKEN,
        )
        setup.testbed.telegram_transport.respond(
            "POST", r"/sendMessage$", telegram_ok({})
        )
        add_booking(setup)
        # The owner turned the recording of calls on (off by default).
        save_call_settings(setup, is_text_back_enabled=False, is_recording_enabled=True)

        body = process_call(setup, post_call_payload(tool_names=("create_booking",)))

        assert body["status"] == "recorded"
        assert body["outcome"] == "booking"
        assert body["is_confirmation_sent"] is True
        [call] = stored_calls(setup)
        assert str(call.id) == body["call_id"]
        assert call.conversation_id == setup.conversation.id
        assert call.from_phone_number == CALLER
        assert call.to_phone_number == ASSISTANT_LINE
        assert call.started_at == 1_790_855_000_000_000
        assert call.duration_seconds == 95
        assert call.cost_micro_usd == 152_300
        assert call.recording_path == "elevenlabs/conversations/conv_1"
        assert call.transcript == (
            "[00:00] assistant: გამარჯობა! AI ასისტენტი.\n"
            "[01:05] customer: მაგიდა ოთხისთვის"
        )
        [usage] = setup.testbed.usage_event_repo.list_by_business_between(
            setup.business.id, Microseconds(0), Microseconds(2**62)
        )
        assert usage.kind is UsageKind.VOICE_SECONDS
        assert usage.quantity == 95
        assert usage.cost_micro_usd == 152_300
        assert ("create", "call") in setup.testbed.audit_actions(setup.business.id)
        [sent] = setup.testbed.telegram_transport.requests_to("/sendMessage")
        assert sent.json()["chat_id"] == "555000111"
        text: str = sent.json()["text"]
        assert text.startswith("Funicular VR: თქვენი ჯავშანი დადასტურებულია")
        assert "19:30" in text
        assert "სტუმრები: 4." in text

    def test_a_refused_confirmation_is_given_up_not_resent(self) -> None:
        """
        The confirmation goes into the outbox for the first messenger that
        can carry it now (Telegram; WhatsApp only within a day of the
        caller's last message there): a refusal there is final, and the
        caller gets no second copy through another messenger.
        """

        setup = build_voice_setup(conversation_language="ru")
        setup.testbed.add_channel(
            setup.business.id,
            ChannelKind.TELEGRAM,
            "funicular_vr_bot",
            TELEGRAM_BOT_TOKEN,
        )
        setup.testbed.add_channel(
            setup.business.id, ChannelKind.WHATSAPP, "106540352242922"
        )
        setup.testbed.telegram_transport.respond(
            "POST",
            r"/sendMessage$",
            {"ok": False, "error_code": 403, "description": "blocked"},
            status_code=403,
        )
        add_booking(setup, party_size=1)

        body = process_call(setup, post_call_payload())
        setup.testbed.run_worker()

        assert body["is_confirmation_sent"] is True
        [refused] = setup.testbed.telegram_transport.requests_to("/sendMessage")
        message: str = refused.json()["text"]
        assert message.startswith("Funicular VR: ваша бронь на ")
        assert "Гостей" not in message
        assert setup.testbed.meta_transport.requests == []
        [confirmation] = queued_call_messages(setup)
        assert confirmation.kind is OutboundMessageKind.CALL_CONFIRMATION
        assert confirmation.status is OutboundMessageStatus.DEAD
        assert confirmation.last_failure_reason is (
            DeliveryFailureReason.RECIPIENT_REFUSED
        )

    def test_a_repeated_report_confirms_once(self) -> None:
        setup = build_voice_setup()
        setup.testbed.add_channel(
            setup.business.id,
            ChannelKind.TELEGRAM,
            "funicular_vr_bot",
            TELEGRAM_BOT_TOKEN,
        )
        setup.testbed.telegram_transport.respond(
            "POST", r"/sendMessage$", telegram_ok({})
        )
        add_booking(setup)

        process_call(setup, post_call_payload())
        assert post_call(setup, post_call_payload()).status_code == 200
        setup.testbed.run_worker()

        [confirmation] = queued_call_messages(setup)
        assert confirmation.status is OutboundMessageStatus.DELIVERED
        assert len(setup.testbed.telegram_transport.requests_to("/sendMessage")) == 1

    def test_no_reachable_messenger_means_no_confirmation(self) -> None:
        setup = build_voice_setup()
        add_booking(setup)

        body = process_call(setup, post_call_payload())

        assert body["outcome"] == "booking"
        assert body["is_confirmation_sent"] is False

    def test_cancelled_bookings_do_not_count(self) -> None:
        setup = build_voice_setup()
        booking = add_booking(setup)
        booking.status = BookingStatus.CANCELLED
        setup.testbed.booking_repo.save(booking)

        assert process_call(setup, post_call_payload())["outcome"] == "information"

    def test_lead_handoff_and_unanswered_outcomes(self) -> None:
        lead_setup = build_voice_setup()
        lead_setup.testbed.lead_repo.save(
            LeadDocument(
                business_id=lead_setup.business.id,
                contact_id=lead_setup.contact.id,
                conversation_id=lead_setup.conversation.id,
                lead_type=LeadType.BANQUET,
                details=LeadDetails("Banquet for 40"),
                source_channel=ChannelKind.PHONE,
            )
        )
        handoff_setup = build_voice_setup()
        handoff_setup.testbed.handoff_repo.save(
            HandoffDocument(
                business_id=handoff_setup.business.id,
                conversation_id=handoff_setup.conversation.id,
                contact_id=handoff_setup.contact.id,
                reason=HandoffReason.COMPLAINT,
                summary=HandoffSummary("Complaint"),
            )
        )
        question_setup = build_voice_setup()

        assert process_call(lead_setup, post_call_payload())["outcome"] == "lead"
        assert process_call(handoff_setup, post_call_payload())["outcome"] == "handoff"
        assert (
            process_call(
                question_setup,
                post_call_payload(tool_names=("record_unanswered_question", "unknown")),
            )["outcome"]
            == "unanswered_question"
        )

    def test_a_held_back_handoff_is_no_handoff(self) -> None:
        # The agent called handoff_to_human, the platform held it back and
        # no handoff was stored: the call is not counted as one.
        setup = build_voice_setup()

        body = process_call(setup, post_call_payload(tool_names=("handoff_to_human",)))

        assert body["outcome"] == "information"

    def test_information_and_abandoned_calls(self) -> None:
        setup = build_voice_setup()

        short = process_call(setup, post_call_payload("conv_short", duration=4))
        silent = process_call(
            setup, post_call_payload("conv_silent", caller_spoke=False)
        )
        informative = process_call(setup, post_call_payload("conv_info"))

        assert short["outcome"] == "abandoned"
        assert silent["outcome"] == "abandoned"
        assert informative["outcome"] == "information"
        conversations = {
            str(call.provider_call_id): call.conversation_id
            for call in stored_calls(setup)
        }
        # Abandoned calls stay without a conversation; an answered call the
        # caller spoke in gets one, so its card shows it.
        assert conversations["conv_short"] is None
        assert conversations["conv_silent"] is None
        assert conversations["conv_info"] is not None
