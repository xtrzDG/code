"use client";

import type { BookingResult, ResourceView } from "@/components/insights/types";
import { Button, Field, TimeField } from "@/components/ui";
import { useI18n } from "@/i18n/client";

import type { BookingFormValues } from "../_lib/manualBooking";
import { useBookingFormState } from "../_lib/useBookingFormState";
import { BookingBasicsFields } from "./BookingBasicsFields";
import { BookingSourceField } from "./BookingSourceField";
import { BookingValueLine } from "./BookingValueLine";

/**
 * A booking started on a free slot of the calendar, in its side panel (a
 * bottom sheet on phones): who (name and phone), the service, the place
 * and the time, prefilled with the slot, and the channel it came by (by
 * phone unless changed; the booking counts under it). POST …/bookings
 * checks the hours and free places. "More details" carries what was typed
 * into the full form (the language, notes, free times).
 */
export function QuickBookingForm({
  resources,
  initialValues,
  onCreated,
  onCancel,
  onMore,
}: {
  resources: readonly ResourceView[];
  initialValues: Partial<BookingFormValues>;
  onCreated: (result: BookingResult) => void;
  onCancel: () => void;
  onMore: (values: BookingFormValues) => void;
}) {
  const { t } = useI18n();
  const state = useBookingFormState({ resources, defaultDate: initialValues.date ?? "", initialValues, onCreated });
  const { values, form, errors, set } = state;

  return (
    <form onSubmit={state.submit} noValidate className="space-y-5" aria-label={t("bookingCalendar.quick.title")}>
      <BookingBasicsFields state={state} />
      <div className="grid gap-4 sm:grid-cols-2">
        {state.unit === "night" ? null : (
          <Field label={t("bookings.form.time")} error={errors.time && t(errors.time)} required>
            {(control) => <TimeField {...control} value={values.time} step={15} onChange={(time) => set("time", time)} />}
          </Field>
        )}
        <BookingSourceField value={values.source} onChange={(source) => set("source", source)} />
      </div>
      <BookingValueLine offer={state.offer} value={state.value} nights={state.nights} />
      <div className="flex flex-wrap items-center justify-end gap-2 border-t border-line pt-4">
        <Button variant="ghost" className="me-auto" onClick={() => onMore(form)} disabled={state.isPending}>
          {t("bookingCalendar.quick.more")}
        </Button>
        <Button variant="secondary" onClick={onCancel} disabled={state.isPending}>
          {t("common.cancel")}
        </Button>
        <Button type="submit" isLoading={state.isPending} loadingText={t("bookings.form.submitting")}>
          {t("bookings.form.submit")}
        </Button>
      </div>
    </form>
  );
}
