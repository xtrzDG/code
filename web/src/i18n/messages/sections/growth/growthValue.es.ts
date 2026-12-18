/** `growthValue.*` in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { growthValueEn } from "./growthValue.en";

export const growthValueEs: Translation<typeof growthValueEn> = {
  label: "Reservas que recuperó el asistente",
  waitlist: { one: "{count} de la lista de espera", other: "{count} de la lista de espera" },
  campaign: { one: "{count} tras un mensaje de visita de regreso", other: "{count} tras mensajes de visita de regreso" },
  worth: "≈ {money}",
  waitlistHint: "Lugares liberados que ocuparon clientes que estaban esperando.",
  campaignHint: "Clientes que volvieron a reservar después del mensaje.",
  rows: {
    waitlistBookings: "Reservas de la lista de espera",
    waitlistValue: "Valor de las reservas de la lista de espera",
    campaignBookings: "Reservas tras mensajes de visita de regreso",
    campaignValue: "Valor de las reservas tras mensajes de visita de regreso",
  },
};
