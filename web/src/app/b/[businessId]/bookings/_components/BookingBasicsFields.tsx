"use client";

import type { useBookingFormState } from "../_lib/useBookingFormState";
import { BookingCustomerFields } from "./BookingCustomerFields";
import { BookingOfferFields } from "./BookingOfferFields";

/** Who and what of a manual booking (the full form and the quick one): the customer, then the offer, date, party and place. */
export function BookingBasicsFields({ state }: { state: ReturnType<typeof useBookingFormState> }) {
  const { values, form, errors, set } = state;
  return (
    <>
      <BookingCustomerFields values={form} errors={errors} set={set} />
      <BookingOfferFields
        values={form}
        errors={errors}
        offers={state.offers}
        places={state.places}
        partyLabel={state.party.label(values.resourceId || state.places[0]?.id)}
        placeLabel={state.placeLabel}
        set={set}
        onOffer={state.chooseOffer}
      />
    </>
  );
}
