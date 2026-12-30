/** `supportAccess.*` texts of platform support in a cabinet, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { supportAccessEn } from "./supportAccess.en";

export const supportAccessFr: Translation<typeof supportAccessEn> = {
  label: "Accès du support de la plateforme",
  owner: {
    title: "Le support de la plateforme consulte votre espace",
    who: "{name} : « {reason} »",
    reason: "Motif : « {reason} »",
    until: "jusqu’à {time}",
    readOnly: "Le support peut seulement consulter ; rien ne peut être modifié sans vous.",
    end: "Mettre fin à l’accès",
    endTitle: "Mettre fin à l’accès du support de la plateforme ?",
    endDescription:
      "Le support quitte immédiatement votre espace, et son autorisation de faire des modifications prend fin elle aussi.",
    ended: "Le support de la plateforme n’a plus accès",
    allow: "Autoriser le support à faire des modifications",
    allowHint:
      "Par exemple, si vous lui avez demandé de configurer l’assistant pour vous. L’autorisation prend fin d’elle-même.",
    allowedUntil: "Le support peut faire des modifications jusqu’à {time}",
    hours: "Pendant combien de temps",
    hourOptions: {
      one: "{count} heure",
      other: "{count} heures",
    },
    dayOption: "Un jour",
    weekOption: "Une semaine",
    allowed: "Le support peut faire des modifications",
    stopped: "Le support ne peut de nouveau que consulter",
    staff: "Seul un propriétaire peut mettre fin à l’accès ou autoriser le support à faire des modifications.",
  },
  support: {
    title: "Vous consultez {name} en tant que support de la plateforme",
    readOnly: "Lecture seule : les modifications sont refusées.",
    canWrite: "Modifications autorisées par le propriétaire jusqu’à {time}",
    until: "L’accès prend fin à {time}",
    leave: "Quitter l’espace",
    left: "Vous avez quitté l’espace",
  },
};
