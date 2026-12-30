/** `leads.*` in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { leadsEn } from "./leads.en";

export const leadsEs: Translation<typeof leadsEn> = {
  loading: "Cargando solicitudes…",
  status: {
    new: "Nueva",
    in_progress: "En curso",
    won: "Ganada",
    lost: "Perdida",
  },
  type: {
    banquet: "Banquete",
    group: "Grupo",
    corporate: "Evento corporativo",
    order: "Pedido",
    viewing: "Visita",
    otherRequest: "Otra solicitud",
  },
  updated: "Solicitud movida a “{status}”",
};
