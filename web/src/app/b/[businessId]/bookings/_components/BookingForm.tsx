"use client";

import Link from "next/link";

import { useBusiness } from "@/components/business/BusinessContext";
import type { BookingResult, ResourceView } from "@/components/insights/types";
import { Alert, Button, Field, ModalFooter, Textarea } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { businessPath } from "@/lib/navigation";

import type { BookingFormValues } from "../_lib/manualBooking";
import { useBookingFormState } from "../_lib/useBookingFormState";
import { BookingBasicsFields } from "./BookingBasicsFields";
import { BookingSourceField } from "./BookingSourceField";
import { BookingTimingFields } from "./BookingTimingFields";
import { BookingValueLine } from "./BookingValueLine";
import { CustomerLanguageSelect } from "./CustomerLanguageSelect";

/**
 * A booking taken by phone or in person (POST …/bookings). The API checks
 * opening hours and free places; "Show free times" offers slots first.
 * The phone is read in the chosen country (the business country first).
 * Choosing a service fills in its length, offers only those who perform
 * it and shows what the booking is worth. From a conversation card the
 * form is prefilled and the booking linked.
 */
export function BookingForm({
  resources,
  defaultDate,
  onCreated,
  onCancel,
  initialValues,
  conversationId,
}: {
  resources: readonly ResourceView[];
  defaultDate: string;
  onCreated: (result: BookingResult) => void;
  onCancel: () => void;
  initialValues?: Partial<BookingFormValues>;
  conversationId?: string;
}) {
  const { t } = useI18n();
  const { business } = useBusiness();
  const state = useBookingFormState({ resources, defaultDate, initialValues, conversationId, onCreated });
  const { values, form, errors, set } = state;

  return (
    <form onSubmit={state.submit} noValidate className="space-y-5">
      {state.activeResources.length === 0 ? (
        <Alert tone="info">
          <p>{t("bookings.form.noResources")}</p>
          <Link
            href={`${businessPath(business.id, "assistant/profile")}?step=booking_rules`}
            className="mt-1 inline-block font-medium text-accent hover:underline"
          >
            {t("bookings.form.toProfile")}
          </Link>
        </Alert>
      ) : null}
      <BookingBasicsFields state={state} />

      <BookingTimingFields
        values={form}
        errors={errors}
        unit={state.unit}
        usualDuration={state.chosenOffer?.duration_minutes ?? null}
        set={set}
        onPick={(slot) => {
          state.setValues((current) => ({
            ...current,
            time: slot.time ?? current.time,
            resourceId: slot.resource_id,
            nights: slot.nights ? String(slot.nights) : current.nights,
          }));
          state.setErrors((current) => ({ ...current, time: undefined, nights: undefined }));
        }}
      />

      <div className="grid gap-4 sm:grid-cols-2">
        <BookingSourceField value={values.source} onChange={(source) => set("source", source)} />
        <CustomerLanguageSelect value={values.language} onChange={(language) => set("language", language)} />
      </div>

      <Field label={t("bookings.form.notes")} error={errors.notes && t(errors.notes)} optionalLabel={t("common.optional")}>
        {(control) => (
          <Textarea
            {...control}
            dir="auto"
            rows={2}
            maxLength={1000}
            placeholder={t("bookings.form.notesPlaceholder")}
            value={values.notes}
            onChange={(event) => set("notes", event.target.value)}
          />
        )}
      </Field>

      <BookingValueLine offer={state.offer} value={state.value} nights={state.nights} />

      <ModalFooter>
        <Button variant="secondary" onClick={onCancel} disabled={state.isPending}>
          {t("common.cancel")}
        </Button>
        <Button type="submit" isLoading={state.isPending} loadingText={t("bookings.form.submitting")}>
          {t("bookings.form.submit")}
        </Button>
      </ModalFooter>
    </form>
  );
}
