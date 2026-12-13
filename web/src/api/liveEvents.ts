/**
 * What the live event stream of a business reports, and which cached
 * queries each change makes out of date. Events name changes by id only;
 * the cabinet reloads the touched lists through the normal API (which
 * checks access and audits views), so nothing here holds customer data.
 */

import type { ServerSentEvent } from "./eventStreamParser";
import type { QueryKey } from "./queryKey";
import { queryKeys } from "./queryKeys";

const LIVE_EVENT_NAMES = [
  "handoff.created",
  "handoff.resolved",
  "handoff.reopened",
  "conversation.message",
  "conversation.assigned",
  "conversation.note",
  "lead.created",
  "lead.changed",
  "booking.created",
  "booking.changed",
  "channel.error",
  "channel.changed",
  "autotest.progress",
  "knowledge_import.progress",
  "assistant.apply",
  "waitlist.changed",
  "webhook.changed",
] as const;

type LiveEventName = (typeof LIVE_EVENT_NAMES)[number];

/** Messages of the stream itself. */
export const STREAM_READY = "stream.ready";
export const STREAM_RESYNC = "stream.resync";

export interface LiveEvent {
  id: string | null;
  event: LiveEventName;
  /** Prefixed ids of what changed (`handoff_…`, `conversation_…`). */
  ids: string[];
  /** When it happened (UNIX microseconds). */
  occurredAt: number;
}

export interface StreamTimings {
  heartbeatSeconds: number;
  lifetimeSeconds: number;
}

const KNOWN_EVENTS: ReadonlySet<string> = new Set(LIVE_EVENT_NAMES);

function readJson(data: string): Record<string, unknown> | null {
  try {
    const value: unknown = JSON.parse(data);
    return value !== null && typeof value === "object" ? (value as Record<string, unknown>) : null;
  } catch {
    return null;
  }
}

/** A change of the business, or null for anything this cabinet does not know. */
export function readLiveEvent(message: ServerSentEvent): LiveEvent | null {
  if (!KNOWN_EVENTS.has(message.event)) {
    return null;
  }
  const data = readJson(message.data) ?? {};
  const ids = Array.isArray(data.ids) ? data.ids.filter((id): id is string => typeof id === "string") : [];
  return {
    id: message.id,
    event: message.event as LiveEventName,
    ids,
    occurredAt: typeof data.occurred_at === "number" ? data.occurred_at : 0,
  };
}

/** The heartbeat and lifetime `stream.ready` announces (defaults when missing). */
export function readStreamTimings(message: ServerSentEvent): StreamTimings {
  const data = readJson(message.data) ?? {};
  const number = (value: unknown, fallback: number) =>
    typeof value === "number" && value > 0 ? value : fallback;
  return { heartbeatSeconds: number(data.heartbeat_seconds, 20), lifetimeSeconds: number(data.lifetime_seconds, 900) };
}

/** Everything the cabinet shows about a business, for `stream.resync`. */
export function everythingOf(businessId: string): QueryKey[] {
  return [
    queryKeys.inbox.all(businessId),
    queryKeys.dashboard.all(businessId),
    queryKeys.conversations.all(businessId),
    queryKeys.handoffs.all(businessId),
    queryKeys.leads.all(businessId),
    queryKeys.bookings.all(businessId),
    queryKeys.channels.all(businessId),
    queryKeys.assistant.all(businessId),
  ];
}

const CONVERSATION_PREFIX = "conversation_";
const NOTE_PREFIX = "conversation_note_";

/** The conversations an event names (an assignment names the assignee too, a note itself). */
export function conversationsIn(event: LiveEvent): string[] {
  return event.ids.filter((id) => id.startsWith(CONVERSATION_PREFIX) && !id.startsWith(NOTE_PREFIX));
}

/** The cached queries a change makes out of date (the counts always among them). */
export function invalidationsFor(event: LiveEvent, businessId: string): QueryKey[] {
  const counts = queryKeys.inbox.all(businessId);
  const dashboard = queryKeys.dashboard.all(businessId);
  switch (event.event) {
    case "handoff.created":
    case "handoff.resolved":
    case "handoff.reopened":
      return [counts, dashboard, queryKeys.handoffs.all(businessId), queryKeys.conversations.all(businessId)];
    case "conversation.message":
      return [
        dashboard,
        ["conversations", businessId, "list"],
        queryKeys.conversations.inboxAll(businessId),
        ...conversationsIn(event).map((conversationId) => queryKeys.conversations.detail(businessId, conversationId)),
      ];
    case "conversation.assigned":
      // The views (Mine, Unassigned), the rows and the cards that show who handles it.
      return [
        counts,
        queryKeys.conversations.inboxAll(businessId),
        ...conversationsIn(event).map((conversationId) => queryKeys.conversations.detail(businessId, conversationId)),
      ];
    case "conversation.note":
      // The notes of the conversation and the note counts on the rows.
      return [
        queryKeys.conversations.inboxAll(businessId),
        ...conversationsIn(event).map((conversationId) => queryKeys.conversations.notes(businessId, conversationId)),
      ];
    case "lead.created":
    case "lead.changed":
      // A request opens or closes: the Requests view and the cards it is on.
      return [counts, dashboard, queryKeys.leads.all(businessId), queryKeys.conversations.all(businessId)];
    case "booking.created":
      // A first booking is a milestone of the setup guide.
      return [counts, dashboard, queryKeys.bookings.all(businessId), queryKeys.setup.progressAll(businessId)];
    case "booking.changed":
      return [counts, dashboard, queryKeys.bookings.all(businessId)];
    case "channel.changed":
      // A second channel is a step of the setup guide.
      return [counts, queryKeys.channels.all(businessId), queryKeys.setup.progressAll(businessId)];
    case "channel.error":
      return [counts, queryKeys.channels.all(businessId)];
    case "autotest.progress":
      // The checks of a version, and of "Apply changes" while it checks.
      return [queryKeys.assistant.all(businessId), queryKeys.setup.applyAll(businessId)];
    case "assistant.apply":
      // "Apply changes" moved on: its progress, the versions, the changes still pending.
      return [queryKeys.setup.all(businessId), queryKeys.assistant.all(businessId), dashboard];
    case "knowledge_import.progress":
      // The import's progress, and its drafts among the knowledge items.
      return [queryKeys.knowledge.all(businessId)];
    case "waitlist.changed":
      // Someone joined, a place was held, taken or given up: the lists, their counts, the value lines.
      return [dashboard, queryKeys.bookings.waitlistAll(businessId), queryKeys.bookings.waitlistSettings(businessId)];
    case "webhook.changed":
      // An endpoint switched off on its own: the Integrations card and its delivery log.
      return [
        queryKeys.integrations.webhooks(businessId),
        ...event.ids.map((webhookId) => queryKeys.integrations.deliveries(businessId, webhookId)),
      ];
  }
}
