/** `setup.*` texts of creating the assistant before it exists, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { setupEn } from "./setup.en";

export const setupFr: Translation<typeof setupEn> = {
  navEntry: "Créer un assistant IA",
  navEntryHint: "Pas à pas, environ 20 minutes",
  eyebrow: "{business}",
  title: "Créons votre assistant IA",
  description:
    "Parlez-nous de votre établissement en quelques étapes simples. Nous préparerons un assistant qui répond à vos clients jour et nuit, prend les réservations et vous prévient quand une personne doit intervenir.",
  start: "Créer un assistant IA",
  continue: "Poursuivre la création",
  progress: { one: "{done} étape sur {total} terminée", other: "{done} étapes sur {total} terminées" },
  duration: "Environ 20 minutes. Vous pouvez vous arrêter et revenir à tout moment.",
  stagesLabel: "Comment ça se passe",
  stages: {
    business: {
      title: "Présentez votre établissement",
      description: "Coordonnées, horaires d’ouverture et ce que vous proposez.",
    },
    rules: {
      title: "Apprenez-lui vos règles",
      description: "Réservations, réponses aux questions fréquentes et quand vous prévenir.",
    },
    meet: {
      title: "Découvrez votre assistant",
      description: "Essayez-le dans un chat, puis activez-le pour vos clients.",
    },
  },
  staffTitle: "L’assistant est en cours de création",
  staffDescription:
    "Le propriétaire de {business} le configure. Les conversations, réservations et demandes apparaîtront ici dès qu’il sera prêt.",
};
