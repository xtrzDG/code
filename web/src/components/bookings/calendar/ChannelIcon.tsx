"use client";

import { IconChannelMark, IconChat, IconFlask, IconPencil } from "@/components/icons";
import { CHANNEL_LABELS } from "@/components/insights/labels";
import type { BookingView } from "@/components/insights/types";
import type { MessageKey } from "@/i18n/translate";
import { CHANNEL_MARK_KEYS, type ChannelMarkKey } from "@/lib/channelMarks";

const isMarked = (channel: string): channel is ChannelMarkKey => (CHANNEL_MARK_KEYS as readonly string[]).includes(channel);

/** Where a booking came from in words: added in the cabinet, else its channel. */
export function bookingSourceKey(booking: Pick<BookingView, "source_channel" | "is_added_by_staff">): MessageKey {
  return booking.is_added_by_staff ? "bookingCalendar.block.addedByStaff" : CHANNEL_LABELS[booking.source_channel];
}

/**
 * The mark of where a booking came from, in the cabinet's outline style:
 * a pencil for one staff added by hand, else its channel's mark (phone,
 * WhatsApp, Instagram, Messenger, Telegram, the website chat), a bubble
 * for another messenger and the flask for the owner's tests. Decorative:
 * the block's name says the source in words.
 */
export function ChannelIcon({
  booking,
  className,
}: {
  booking: Pick<BookingView, "source_channel" | "is_added_by_staff">;
  className?: string;
}) {
  const props = { className, "aria-hidden": true, "data-channel": booking.is_added_by_staff ? "staff" : booking.source_channel };
  if (booking.is_added_by_staff) {
    return <IconPencil {...props} />;
  }
  if (isMarked(booking.source_channel)) {
    return <IconChannelMark {...props} mark={booking.source_channel} />;
  }
  return booking.source_channel === "owner_test" ? <IconFlask {...props} /> : <IconChat {...props} />;
}
