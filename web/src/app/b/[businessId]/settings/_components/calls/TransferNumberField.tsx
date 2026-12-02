"use client";

import { useState } from "react";

import { useBusiness } from "@/components/business/BusinessContext";
import { PhoneField } from "@/components/setup/edit/PhoneField";
import { useProfileField } from "@/components/setup/edit/useProfileField";
import { useI18n } from "@/i18n/client";
import { formatPhone } from "@/lib/phone";

/**
 * The staff number transfers go to: the profile's phone for calls that
 * need a person (`contacts.handoff_phone_number`, the same field as in the
 * profile editor), typed in any format and saved by itself; the API says
 * why a number calls cannot go to is refused. Empty: a manager's mobile
 * from Settings → Notifications, when there is one. `onSaved` reloads the
 * settings, so the card shows where calls go now.
 */
export function TransferNumberField({ stored, onSaved }: { stored: string | null; onSaved: () => void }) {
  const { t } = useI18n();
  const { business } = useBusiness();
  const [phone, setPhone] = useState(() => formatPhone(stored));
  const saved = useProfileField(business.id, phone.trim(), (value) => ({ contacts: { handoff_phone_number: value || null } }), {
    onSaved,
  });

  return (
    <div className="sm:max-w-md">
      <PhoneField
        label={t("callSettings.transfers.number")}
        hint={t("callSettings.transfers.numberHint")}
        value={phone}
        onChange={setPhone}
        error={saved.error}
      />
    </div>
  );
}
