/** `inboxTriage.*` in French: density, keys and bulk actions in the inbox (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { inboxTriageEn } from "./inboxTriage.en";

export const inboxTriageFr: Translation<typeof inboxTriageEn> = {
  density: {
    label: "Lignes",
    comfortable: "Aérées",
    compact: "Compactes",
  },
  resize: {
    label: "Largeur de la liste des conversations",
    hint: "Faites glisser, ou utilisez les flèches. Un double-clic rétablit la largeur habituelle.",
  },
  keys: {
    open: "Raccourcis clavier",
    title: "Raccourcis clavier",
    description: "Parcourez la liste sans la souris. Les touches fonctionnent tant que vous ne saisissez pas de texte.",
    listHint: "J et K parcourent la liste, E marque comme résolu, A prend la conversation en charge, X la sélectionne, le point d’interrogation affiche toutes les touches.",
    resolveNote: "Résolu : une conversation en attente d’une personne revient à l’assistant, et une demande ouverte est marquée comme gagnée. Vous pouvez annuler depuis le message qui suit.",
    actions: {
      next: "Conversation suivante",
      previous: "Conversation précédente",
      open: "Ouvrir la conversation",
      resolve: "Marquer comme résolu",
      assign: "La prendre en charge",
      select: "La sélectionner pour une action groupée",
      search: "Rechercher",
      help: "Afficher ces touches",
      clear: "Effacer la sélection",
    },
  },
  select: {
    row: "Sélectionner la conversation avec {name}",
    all: "Sélectionner toutes les conversations à résoudre",
    count: {
      one: "{count} sélectionnée",
      other: "{count} sélectionnées",
    },
    resolve: "Marquer comme résolu",
    clear: "Effacer la sélection",
  },
  resolved: {
    one: "{count} conversation résolue",
    other: "{count} conversations résolues",
  },
  resolvedPartly: "{done} sur {total} résolues. Quelqu’un a modifié les autres juste avant ; la liste montre où elles en sont.",
  undone: "Modification annulée",
  undonePartly: "Certaines n’ont pas pu être rétablies : quelqu’un les a modifiées entre-temps. La liste montre où elles en sont.",
  nothingToResolve: "Rien à résoudre ici : personne n’est attendu dans cette conversation et aucune demande n’est ouverte.",
  alreadyYours: "Vous prenez déjà en charge cette conversation.",
  age: {
    now: "maintenant",
    minutes: "{count} min",
    hours: "{count} h",
    days: "{count} j",
  },
  details: {
    source: "Provenance",
    assignee: "Prise en charge par",
    lastMessage: "Dernier message",
  },
};
