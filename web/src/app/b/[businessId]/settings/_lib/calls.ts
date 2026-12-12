/**
 * Settings → Calls: the owner's form (summaries, text-backs, the WhatsApp
 * template name, the SMS fallback, the recording of calls, the transfers
 * to staff in rare cases), what a caller who did not get through would get
 * with it, why SMS may not be a choice, and the labels of the latest
 * text-backs.
 */

import type { ReasonMessages } from "@/api/errors";
import type { RequestBody, Schema } from "@/api/types";
import type { BadgeTone } from "@/components/ui";
import type { MessageKey } from "@/i18n/translate";

export type CallSettingsView = Schema<"CallSettingsView">;

/** Why the API refused the settings (`reasons[].code`), in words. */
export const CALL_SETTINGS_REFUSALS: ReasonMessages = {
  marketing_template: () => ({ key: "callSettings.textBack.marketingTemplate" }),
};
export type CallSettingsBody = RequestBody<"/v1/businesses/{business_id}/call-settings", "put">;
export type TextBackView = Schema<"TextBackView">;
export type TextBackPage = Schema<"TextBackPage">;
export type TextBackStatus = Schema<"TextBackStatus">;
export type TextBackChannel = Schema<"TextBackChannel">;
export type MissedCallReason = Schema<"MissedCallReason">;
export type TextBackSkipReason = Schema<"TextBackSkipReason">;
type SmsUnavailableReason = Schema<"SmsUnavailableReason">;

/** Settings → Calls lists the latest text-backs only (the API pages further). */
export const TEXT_BACK_LIST_SIZE = 20;

/**
 * What a caller hears at the start of every call, sentence by sentence, as
 * the API's greeting says it (BuildCallGreetingUseCase): who answers, that
 * the call is recorded only while recording is on, how to reach a person,
 * and always where the privacy notice is (said once, last).
 */
export function callerNoticeKeys(isRecording: boolean): MessageKey[] {
  return [
    "callSettings.recording.noticeGreeting",
    ...(isRecording ? (["callSettings.recording.noticeRecorded"] as const) : []),
    "callSettings.recording.noticeOperator",
    "callSettings.recording.noticePrivacy",
  ];
}

/** What Meta accepts as a template name (the API checks the same). */
const TEMPLATE_NAME_PATTERN = /^[a-z0-9_]{1,512}$/;

export interface CallSettingsForm {
  isSummaryEnabled: boolean;
  isTextBackEnabled: boolean;
  /** As typed; an empty name means "no WhatsApp template". */
  templateName: string;
  isSmsFallbackEnabled: boolean;
  /** Off unless the owner turns it on: the audio of calls is kept. */
  isRecordingEnabled: boolean;
  /** Transfers to staff in rare cases, off by default; turning them on confirms the staff were told. */
  isStaffTransferConfirmed: boolean;
}

export function callSettingsForm(view: CallSettingsView): CallSettingsForm {
  return {
    isSummaryEnabled: view.is_summary_enabled,
    isTextBackEnabled: view.is_text_back_enabled,
    templateName: view.text_back_template_name ?? "",
    isSmsFallbackEnabled: view.is_sms_fallback_enabled,
    isRecordingEnabled: view.is_recording_enabled,
    isStaffTransferConfirmed: view.is_staff_transfer_confirmed,
  };
}

export function callSettingsBody(form: CallSettingsForm): CallSettingsBody {
  const templateName = form.templateName.trim();
  return {
    is_summary_enabled: form.isSummaryEnabled,
    is_text_back_enabled: form.isTextBackEnabled,
    text_back_template_name: templateName === "" ? null : templateName,
    is_sms_fallback_enabled: form.isSmsFallbackEnabled,
    is_recording_enabled: form.isRecordingEnabled,
    is_staff_transfer_confirmed: form.isStaffTransferConfirmed,
  };
}

/** The error under the template name, or null when it can be saved. */
export function templateNameError(form: CallSettingsForm): MessageKey | null {
  const templateName = form.templateName.trim();
  if (templateName === "" || TEMPLATE_NAME_PATTERN.test(templateName)) {
    return null;
  }
  return "callSettings.textBack.templateInvalid";
}

export function isSameCallSettings(form: CallSettingsForm, view: CallSettingsView): boolean {
  const body = callSettingsBody(form);
  return (
    body.is_summary_enabled === view.is_summary_enabled &&
    body.is_text_back_enabled === view.is_text_back_enabled &&
    (body.text_back_template_name ?? null) === (view.text_back_template_name ?? null) &&
    body.is_sms_fallback_enabled === view.is_sms_fallback_enabled &&
    body.is_recording_enabled === view.is_recording_enabled &&
    body.is_staff_transfer_confirmed === view.is_staff_transfer_confirmed
  );
}

/**
 * The Undo toast of a save that switched something off (callers stop
 * getting a message, staff stop getting summaries, calls are no longer
 * recorded or put through to staff), or null.
 */
export function turnedOffText(before: CallSettingsForm, after: CallSettingsForm): MessageKey | null {
  if (before.isStaffTransferConfirmed && !after.isStaffTransferConfirmed) {
    return "callSettings.transfers.turnedOff";
  }
  if (before.isRecordingEnabled && !after.isRecordingEnabled) {
    return "callSettings.recording.turnedOff";
  }
  if (before.isTextBackEnabled && !after.isTextBackEnabled) {
    return "callSettings.textBack.turnedOff";
  }
  if (before.isSmsFallbackEnabled && !after.isSmsFallbackEnabled) {
    return "callSettings.textBack.smsTurnedOff";
  }
  return before.isSummaryEnabled && !after.isSummaryEnabled ? "callSettings.summaries.turnedOff" : null;
}

export type TextBackReadiness = "off" | "whatsapp" | "sms" | "none";

/**
 * What a caller who did not get through gets with these choices: the
 * WhatsApp template (a connected number and a template name), else an SMS
 * (allowed and set up on the platform), else nothing.
 */
export function textBackReadiness(form: CallSettingsForm, view: CallSettingsView): TextBackReadiness {
  if (!form.isTextBackEnabled) {
    return "off";
  }
  if (view.is_whatsapp_connected && form.templateName.trim() !== "") {
    return "whatsapp";
  }
  if (form.isSmsFallbackEnabled && view.is_sms_available) {
    return "sms";
  }
  return "none";
}

/** Why text-backs cannot go by SMS (`sms_unavailable_reason`), in words. */
export const SMS_UNAVAILABLE_TEXTS: Record<SmsUnavailableReason, MessageKey> = {
  no_sender: "callSettings.textBack.smsNoSender",
  not_configured: "callSettings.textBack.smsMissing",
  business_registration_required: "callSettings.textBack.smsNeedsRegistration",
};

/**
 * Why a caller who did not get through cannot be texted by SMS, or null
 * while SMS is available. Without a reason (an API of the release before)
 * it is the general "not available right now".
 */
export function smsUnavailableText(view: CallSettingsView): MessageKey | null {
  if (view.is_sms_available) {
    return null;
  }
  return view.sms_unavailable_reason ? SMS_UNAVAILABLE_TEXTS[view.sms_unavailable_reason] : "callSettings.textBack.smsMissing";
}

/** What the readiness line says: with SMS unavailable, "nothing yet" names WhatsApp only. */
export function textBackReadinessText(readiness: TextBackReadiness, view: CallSettingsView): MessageKey {
  return readiness === "none" && !view.is_sms_available ? "callSettings.textBack.readiness.noneWithoutSms" : READINESS_TEXTS[readiness];
}

export interface SmsSwitchState {
  isChecked: boolean;
  isDisabled: boolean;
  hint: MessageKey;
}

/**
 * The SMS fallback's switch: a choice only with text-backs on and SMS
 * available, its hint saying why not (text-backs first, then why SMS is
 * unavailable). The owner's stored choice is kept as it is meanwhile: the
 * switch shows off, and saving sends the stored value back unchanged.
 */
export function smsSwitchState(form: CallSettingsForm, view: CallSettingsView): SmsSwitchState {
  const unavailable = smsUnavailableText(view);
  return {
    isChecked: form.isTextBackEnabled && form.isSmsFallbackEnabled && view.is_sms_available,
    isDisabled: !form.isTextBackEnabled || unavailable !== null,
    hint: form.isTextBackEnabled ? (unavailable ?? "callSettings.textBack.smsHint") : "callSettings.textBack.smsNeedsTextBack",
  };
}

export type TransferReadiness = "ready" | "off" | "noNumber";

/**
 * Whether a caller is put through to staff (in rare cases, while the
 * business is open): the owner's switch, which also confirms the staff
 * notice, and a staff number calls may go to are both needed. Off, a
 * caller who needs a person leaves a callback request in the Inbox.
 */
export function transferReadiness(form: CallSettingsForm, view: CallSettingsView): TransferReadiness {
  if (!form.isStaffTransferConfirmed) {
    return "off";
  }
  return view.transfer_phone_number ? "ready" : "noNumber";
}

export const TRANSFER_READINESS_TEXTS: Record<TransferReadiness, MessageKey> = {
  ready: "callSettings.transfers.readiness.ready",
  off: "callSettings.transfers.readiness.off",
  noNumber: "callSettings.transfers.readiness.noNumber",
};

export const TRANSFER_READINESS_TONES: Record<TransferReadiness, "info" | "success" | "warning"> = {
  ready: "success",
  off: "info",
  noNumber: "warning",
};

export const READINESS_TEXTS: Record<TextBackReadiness, MessageKey> = {
  off: "callSettings.textBack.readiness.off",
  whatsapp: "callSettings.textBack.readiness.whatsapp",
  sms: "callSettings.textBack.readiness.sms",
  none: "callSettings.textBack.readiness.none",
};

export const READINESS_TONES: Record<TextBackReadiness, "info" | "success" | "warning"> = {
  off: "info",
  whatsapp: "success",
  sms: "success",
  none: "warning",
};

export const TEXT_BACK_STATUS_LABELS: Record<TextBackStatus, MessageKey> = {
  queued: "callSettings.history.statuses.queued",
  sent: "callSettings.history.statuses.sent",
  failed: "callSettings.history.statuses.failed",
  skipped: "callSettings.history.statuses.skipped",
};

export const TEXT_BACK_STATUS_TONES: Record<TextBackStatus, BadgeTone> = {
  queued: "info",
  sent: "success",
  failed: "danger",
  skipped: "neutral",
};

export const TEXT_BACK_CHANNEL_LABELS: Record<TextBackChannel, MessageKey> = {
  whatsapp: "callSettings.history.channels.whatsapp",
  sms: "callSettings.history.channels.sms",
};

export const MISSED_CALL_REASON_LABELS: Record<MissedCallReason, MessageKey> = {
  no_answer: "callSettings.history.reasons.no_answer",
  busy: "callSettings.history.reasons.busy",
  abandoned: "callSettings.history.reasons.abandoned",
  line_failed: "callSettings.history.reasons.line_failed",
  not_started: "callSettings.history.reasons.not_started",
  no_speech: "callSettings.history.reasons.no_speech",
  transfer_unanswered: "callSettings.history.reasons.transfer_unanswered",
  callback_requested: "callSettings.history.reasons.callback_requested",
};

export const SKIP_REASON_LABELS: Record<TextBackSkipReason, MessageKey> = {
  turned_off: "callSettings.history.skipReasons.turned_off",
  opted_out: "callSettings.history.skipReasons.opted_out",
  already_texted: "callSettings.history.skipReasons.already_texted",
  daily_limit: "callSettings.history.skipReasons.daily_limit",
  in_conversation: "callSettings.history.skipReasons.in_conversation",
  no_channel: "callSettings.history.skipReasons.no_channel",
  not_live: "callSettings.history.skipReasons.not_live",
  no_caller_number: "callSettings.history.skipReasons.no_caller_number",
  too_late: "callSettings.history.skipReasons.too_late",
};
