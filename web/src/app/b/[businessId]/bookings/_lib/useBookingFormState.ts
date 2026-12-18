"use client";

import { useState, type FormEvent } from "react";

import { useNiche } from "@/api/catalog";
import { api } from "@/api/client";
import { useBookableOffers } from "@/api/offers";
import { useMutation } from "@/api/useMutation";
import { useBusiness } from "@/components/business/BusinessContext";
import type { BookingResult, ManualBookingBody, ResourceView } from "@/components/insights/types";
import { usePartyWording } from "@/components/insights/usePartyWording";
import { useI18n } from "@/i18n/client";
import { capitalizeFirst } from "@/lib/format";
import { bookingValue, sortOffers } from "@/lib/offers";

import { bookedOffer, placesForOffer, withOffer } from "./bookingOffers";
import { BOOKING_REFUSAL_MESSAGES } from "./bookingRefusals";
import { bookingUnitFor, validateBookingForm, type BookingFormErrors, type BookingFormValues } from "./manualBooking";

/**
 * A manual booking's form (the full form and the calendar's quick one):
 * its values (prefilled), the party size until staff type one (2 guests,
 * else 1 client), the chosen offer with its unit, places and value, and
 * the POST …/bookings that the API checks (opening hours, free places).
 */
export function useBookingFormState({
  resources,
  defaultDate,
  initialValues,
  conversationId,
  onCreated,
}: {
  resources: readonly ResourceView[];
  defaultDate: string;
  initialValues?: Partial<BookingFormValues>;
  conversationId?: string;
  onCreated: (result: BookingResult) => void;
}) {
  const { t, locale } = useI18n();
  const { business } = useBusiness();
  const businessId = business.id;
  const niche = useNiche(business.niche_key).data?.niche;
  const party = usePartyWording();
  const allOffers = useBookableOffers(businessId).data ?? [];
  const offers = sortOffers(allOffers, locale);
  const activeResources = resources.filter((resource) => resource.is_active);

  const [values, setValues] = useState<BookingFormValues>({
    contactName: "",
    phone: "",
    date: defaultDate,
    time: "",
    nights: "1",
    partySize: "",
    resourceId: "",
    serviceId: "",
    duration: "",
    notes: "",
    source: "phone",
    language: business.default_language,
    country: business.country_code,
    ...initialValues,
  });
  const [errors, setErrors] = useState<BookingFormErrors>({});
  // Until staff type a number, a booking is for 2 guests, or for 1 client or participant.
  const [isPartyTyped, setPartyTyped] = useState(initialValues?.partySize !== undefined);
  const form = isPartyTyped ? values : { ...values, partySize: party.noun(values.resourceId || null) === "guests" ? "2" : "1" };
  const chosenOffer = allOffers.find((offer) => offer.id === values.serviceId) ?? null;
  const unit = bookingUnitFor(resources, values.resourceId, chosenOffer);
  const places = placesForOffer(chosenOffer, resources, allOffers);
  const offer = bookedOffer(values, resources, allOffers);
  const nights = unit === "night" && /^\d+$/.test(values.nights) && Number(values.nights) > 0 ? Number(values.nights) : null;
  const value = bookingValue(offer, { date: values.date, nights }, business.currency_code);
  // A business booking one kind of resource names it ("Master", "Table"); a mixed one says "Place".
  const placeLabel =
    niche && activeResources.length > 0 && activeResources.every((resource) => resource.kind === niche.resource_kind)
      ? capitalizeFirst(niche.resource_noun, locale)
      : t("bookings.form.resource");

  const create = useMutation(
    (body: ManualBookingBody) =>
      api.POST("/v1/businesses/{business_id}/bookings", { params: { path: { business_id: businessId } }, body }),
    { errorMessages: { conflict: "bookings.errors.conflict" }, reasonMessages: BOOKING_REFUSAL_MESSAGES },
  );

  const set = <Key extends keyof BookingFormValues>(key: Key, next: BookingFormValues[Key]) => {
    if (key === "partySize") {
      setPartyTyped(true);
    }
    setValues((current) => ({ ...current, [key]: next }));
    setErrors((current) => ({ ...current, [key]: undefined }));
  };

  const chooseOffer = (offerId: string) => {
    const next = allOffers.find((item) => item.id === offerId) ?? null;
    setValues((current) => withOffer(current, next, resources, allOffers));
    setErrors((current) => ({ ...current, resourceId: undefined, duration: undefined }));
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    const result = validateBookingForm(form, unit, chosenOffer);
    if (!result.ok) {
      setErrors(result.errors);
      return;
    }
    const created = await create.run(conversationId ? { ...result.body, conversation_id: conversationId } : result.body);
    if (created.ok) {
      onCreated(created.data);
    }
  };

  return {
    values,
    setValues,
    form,
    errors,
    setErrors,
    set,
    chooseOffer,
    submit,
    isPending: create.isPending,
    offers,
    chosenOffer,
    unit,
    places,
    offer,
    nights,
    value,
    party,
    placeLabel,
    activeResources,
  };
}
