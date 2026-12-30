/** `adminChurn.*` texts of the platform admin's Metrics page, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminChurnEn } from "./adminChurn.en";

export const adminChurnFr: Translation<typeof adminChurnEn> = {
  title: "Pourquoi les propriétaires résilient",
  description:
    "Les résiliations de la période selon le motif choisi par le propriétaire, les offres acceptées à la place, les pauses saisonnières et les messages envoyés 14 et 30 jours après une résiliation.",
  empty: "Aucune résiliation, offre ni pause sur cette période.",
  stats: {
    cancellations: "Résiliations",
    saved: "Restés grâce à une offre",
    pausesScheduled: "Pauses programmées",
    pausesEnded: "Pauses terminées",
    winBackSent: "Messages de reconquête",
    returned: "Revenus après l’un d’eux",
  },
  reason: "Motif",
  cancelled: "Résilié",
  tookOffer: "A accepté l’offre à la place",
  noReason: "Non demandé (avant la question)",
  offersTitle: "Offres acceptées",
  commentsTitle: "Dans les mots des propriétaires",
  openClient: "Ouvrir le client",
};
