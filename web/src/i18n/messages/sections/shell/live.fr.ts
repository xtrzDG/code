/** `live.*` texts of the live cabinet, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { liveEn } from "./live.en";

export const liveFr: Translation<typeof liveEn> = {
  status: {
    live: "En direct",
    connecting: "Connexion…",
    reconnecting: "Reconnexion…",
    paused: "Mises à jour en direct en pause",
  },
  updatedJustNow: "Mis à jour à l’instant",
  updatedMinutesAgo: {
    one: "Mis à jour il y a {count} minute",
    other: "Mis à jour il y a {count} minutes",
  },
  updatedAt: "Mis à jour à {time}",
  updating: "Mise à jour…",
  liveHint: "Cette page se met à jour d’elle-même quand des clients écrivent, réservent ou ont besoin d’une personne.",
  reconnectingHint: "La connexion a été interrompue et nous réessayons. Vous pouvez aussi réessayer maintenant.",
  reconnect: "Réessayer maintenant",
  needsPersonTitle: "Un client a besoin d’une personne",
  needsPersonOpen: "Ouvrir",
  sound: "Signal sonore quand quelqu’un a besoin d’une personne",
  soundHint: "Un son bref sur cet appareil quand une conversation est transmise à votre équipe.",
};
