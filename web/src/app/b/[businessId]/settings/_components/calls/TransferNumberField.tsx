"use client";

import { useState } from "react";

import { useBusiness } from "@/components/business/BusinessContext";
import { SavePill } from "@/components/forms/SavePill";
import { PhoneField } from "@/components/setup/edit/PhoneField";
import { useProfileField } from "@/components/setup/edit/useProfileField";
import { SaveTrackerProvider } from "@/components/setup/SaveTracker";
import { useI18n } from "@/i18n/client";
import { formatPhone } from "@/lib/phone";
import type { SaveState } from "@/components/forms/saveTracking";

/**
 * The staff number transfers go to: the profile's phone for calls that
 * need a person (`contacts.handoff_phone_number`, the same field as in the
 * profile editor), typed in any format and saved by itself; the API says
 * why a number calls cannot go to is refused. Empty: a manager's mobile
 * from Settings → Notifications, when there is one. `onSaved` reloads the
 * settings, so the card shows where calls go now. Its own save tracker
 * gives the field the same "Saving…", "Saved", "Not saved" mark as the
 * card's switches.
 */
export function TransferNumberField({ stored, onSaved }: { stored: string | null; onSaved: () => void }) {
  const [savedAt, setSavedAt] = useState<number | null>(null);
  return (
    <SaveTrackerProvider onSaved={() => setSavedAt(Date.now())}>
      {(state) => <NumberInput stored={stored} onSaved={onSaved} state={state} savedAt={savedAt} />}
    </SaveTrackerProvider>
  );
}

function NumberInput({
  stored,
  onSaved,
  state,
  savedAt,
}: {
  stored: string | null;
  onSaved: () => void;
  state: SaveState;
  savedAt: number | null;
}) {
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
        status={<SavePill state={{ status: state, savedAt }} onRetry={() => void saved.flush()} />}
      />
    </div>
  );
}
