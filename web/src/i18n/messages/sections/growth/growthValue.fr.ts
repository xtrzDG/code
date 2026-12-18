/** `growthValue.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { growthValueEn } from "./growthValue.en";

export const growthValueFr: Translation<typeof growthValueEn> = {
  label: "Réservations récupérées par l’assistant",
  waitlist: { one: "{count} depuis la liste d’attente", other: "{count} depuis la liste d’attente" },
  campaign: { one: "{count} après un message de retour", other: "{count} après des messages de retour" },
  worth: "≈ {money}",
  waitlistHint: "Places libérées reprises par des clients qui attendaient.",
  campaignHint: "Clients qui ont réservé de nouveau après le message.",
  rows: {
    waitlistBookings: "Réservations depuis la liste d’attente",
    waitlistValue: "Valeur des réservations depuis la liste d’attente",
    campaignBookings: "Réservations après des messages de retour",
    campaignValue: "Valeur des réservations après des messages de retour",
  },
};
