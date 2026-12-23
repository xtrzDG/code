/** `adminReplyGuard.*` texts of the reply-guard card on the platform admin's client page, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminReplyGuardEn } from "./adminReplyGuard.en";

export const adminReplyGuardEs: Translation<typeof adminReplyGuardEn> = {
  title: "Filtro de respuestas, 7 días",
  description:
    "Respuestas que el filtro retuvo porque cifras, afirmaciones o datos de contacto no estaban respaldados por los datos del negocio, y mensajes que intentaron cambiar las instrucciones del asistente.",
  checked: "Respuestas revisadas",
  heldBack: "Retenidas",
  heldBackShare: "{share} de las respuestas",
  rewritten: "Reescritas una vez",
  handedOff: "Pasadas al personal",
  injectionFlags: "Intentos de inyección",
  heldBackNote:
    "El filtro retuvo al menos una de cada seis respuestas. Revisa los datos y los precios del negocio: al asistente le falta algo que preguntan los clientes.",
  probedNote:
    "Alguien sigue intentando cambiar las instrucciones del asistente. Tras tres intentos, el contacto se bloquea durante un día; revisa las conversaciones.",
  empty: "No hay respuestas revisadas en los últimos 7 días.",
  issueLabel: "Pico de respuestas retenidas",
  fold: "{share} retenidas",
};
