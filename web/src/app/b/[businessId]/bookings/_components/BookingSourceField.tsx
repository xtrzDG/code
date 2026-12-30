"use client";

import { CHANNEL_LABELS, CUSTOMER_CHANNELS } from "@/components/insights/labels";
import type { ChannelKind } from "@/components/insights/types";
import { Field, Select } from "@/components/ui";
import { useI18n } from "@/i18n/client";

/**
 * Where a booking taken by staff came from (by phone, in person, a
 * message…): it is counted under that channel, so the choice shows on
 * every form that takes one, the quick one included.
 */
export function BookingSourceField({ value, onChange }: { value: ChannelKind; onChange: (source: ChannelKind) => void }) {
  const { t } = useI18n();
  return (
    <Field label={t("bookings.form.source")}>
      {(control) => (
        <Select {...control} value={value} onChange={(event) => onChange(event.target.value as ChannelKind)}>
          {CUSTOMER_CHANNELS.map((channel) => (
            <option key={channel} value={channel}>
              {t(CHANNEL_LABELS[channel])}
            </option>
          ))}
        </Select>
      )}
    </Field>
  );
}
