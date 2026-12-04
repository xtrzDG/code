/** `tunnel.*` texts of the setup tunnel's frame, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { tunnelEn } from "./tunnel.en";

export const tunnelFr: Translation<typeof tunnelEn> = {
  pageTitle: "Créer un assistant IA",
  newAssistant: "Nouvel assistant",
  railLabel: "Étapes de configuration",
  steps: {
    business: "Votre établissement",
    place: "Où vous trouver",
    offer: "Ce que vous proposez",
    hours: "Horaires et réservations",
    people: "Qui vous aide",
    channels: "Où écrivent les clients",
    try: "Essayer",
    launch: "Lancement",
  },
  stepOf: "Étape {number} sur {total}",
  stepState: {
    done: "terminée",
    skipped: "ignorée",
    current: "étape en cours",
    todo: "à faire",
  },
  announce: "Étape {number} sur {total} : {title}",
  announceFinale: "Votre assistant est en ligne",
  back: "Retour",
  continue: "Continuer",
  skip: "Passer pour l’instant",
  enterHint: "ou appuyez sur Entrée",
  exit: "Enregistrer et quitter",
  saving: "Enregistrement…",
  saved: "Enregistré",
  saveFailed: "Pas encore enregistré",
  ownerOnlyTitle: "Le propriétaire crée l’assistant",
  ownerOnlyText: "Seul un propriétaire de {business} peut le configurer. Les conversations, réservations et demandes apparaîtront dans votre espace une fois l’assistant en ligne.",
  openCabinet: "Ouvrir votre espace",
};
