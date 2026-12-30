"use client";

import { useBusiness } from "@/components/business/BusinessContext";
import { IconChat, IconClock, IconPhone, IconXCircle } from "@/components/icons";
import type { BookingView } from "@/components/insights/types";
import { Button, ButtonLink, buttonClasses } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { conversationPath } from "@/lib/navigation";
import { formatPhone } from "@/lib/phone";

import { bookingActions, hasStarted } from "../_lib/bookingList";
import { useLocalNow } from "../_lib/useLocalNow";
import type { BookingsPage } from "../_lib/useBookingsPage";

/**
 * The calendar panel's first row for a booking: call the customer (tel:),
 * open the conversation the assistant had with them, move it to another
 * time (the keyboard's way besides the arrows) and cancel it, each when
 * it applies. The rest stays in the panel's footer.
 */
export function BookingPanelActions({ booking, page }: { booking: BookingView; page: BookingsPage }) {
  const { t } = useI18n();
  const { business } = useBusiness();
  const localNow = useLocalNow(booking.timezone);
  const actions = bookingActions(booking.status, hasStarted(booking, localNow));
  const small = "sm" as const;
  return (
    <div role="group" aria-label={t("bookingCalendar.panel.actions")} className="flex flex-wrap gap-2">
      {booking.contact_phone_number ? (
        <a
          href={`tel:${booking.contact_phone_number}`}
          className={buttonClasses({ variant: "secondary", size: small })}
          aria-label={t("insights.callPhone", { phone: formatPhone(booking.contact_phone_number) })}
        >
          <IconPhone className="size-4" aria-hidden />
          <span>{t("bookingCalendar.panel.call")}</span>
        </a>
      ) : null}
      {booking.conversation_id ? (
        <ButtonLink
          variant="secondary"
          size={small}
          href={conversationPath(business.id, booking.conversation_id)}
          leadingIcon={<IconChat className="size-4" aria-hidden />}
        >
          {t("bookingCalendar.panel.conversation")}
        </ButtonLink>
      ) : null}
      {actions.reschedule ? (
        <Button
          variant="secondary"
          size={small}
          leadingIcon={<IconClock className="size-4" aria-hidden />}
          onClick={() => page.setDialog({ kind: "reschedule", booking })}
        >
          {t("bookings.actions.reschedule")}
        </Button>
      ) : null}
      {actions.cancel ? (
        <Button variant="danger-ghost" size={small} leadingIcon={<IconXCircle className="size-4" aria-hidden />} onClick={() => page.openCancel(booking)}>
          {t("bookings.actions.cancel")}
        </Button>
      ) : null}
    </div>
  );
}
