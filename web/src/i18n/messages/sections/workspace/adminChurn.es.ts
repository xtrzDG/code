/** `adminChurn.*` texts of the platform admin's Metrics page, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminChurnEn } from "./adminChurn.en";

export const adminChurnEs: Translation<typeof adminChurnEn> = {
  title: "Por qué cancelan los propietarios",
  description:
    "Cancelaciones del periodo según el motivo que eligió el propietario, ofertas aceptadas en su lugar, pausas de temporada y los mensajes enviados 14 y 30 días después de una cancelación.",
  empty: "No hubo cancelaciones, ofertas ni pausas en este periodo.",
  stats: {
    cancellations: "Cancelaron",
    saved: "Se quedaron con una oferta",
    pausesScheduled: "Pausas programadas",
    pausesEnded: "Pausas terminadas",
    winBackSent: "Mensajes de recuperación",
    returned: "Volvieron después de uno",
  },
  reason: "Motivo",
  cancelled: "Cancelaron",
  tookOffer: "Aceptaron la oferta",
  noReason: "No se preguntó (antes de la pregunta)",
  offersTitle: "Ofertas aceptadas",
  commentsTitle: "En palabras de los propietarios",
  openClient: "Abrir el cliente",
};
