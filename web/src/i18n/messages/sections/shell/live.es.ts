/** `live.*` texts of the live cabinet, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { liveEn } from "./live.en";

export const liveEs: Translation<typeof liveEn> = {
  status: {
    live: "En tiempo real",
    connecting: "Conectando…",
    reconnecting: "Reconectando…",
    paused: "Actualizaciones en tiempo real en pausa",
  },
  updatedJustNow: "Actualizado hace un momento",
  updatedMinutesAgo: {
    one: "Actualizado hace {count} minuto",
    other: "Actualizado hace {count} minutos",
  },
  updatedAt: "Actualizado a las {time}",
  updating: "Actualizando…",
  liveHint: "Esta página se actualiza sola cuando los clientes escriben, reservan o necesitan a una persona.",
  reconnectingHint: "Se cortó la conexión y seguimos intentando. También puedes intentarlo ahora.",
  reconnect: "Intentar ahora",
  needsPersonTitle: "Un cliente necesita a una persona",
  needsPersonOpen: "Abrir",
  sound: "Sonido cuando alguien necesita a una persona",
  soundHint: "Un sonido breve en este dispositivo cuando una conversación pasa a tu equipo.",
};
