/** `inbox.*` in French: the team inbox (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { inboxEn } from "./inbox.en";

export const inboxFr: Translation<typeof inboxEn> = {
  title: "Boîte de réception",
  viewsLabel: "Afficher les conversations",
  views: {
    needs_person: "Une personne doit répondre",
    requests: "Demandes",
    mine: "Les miennes",
    unassigned: "Non attribuées",
    all: "Toutes",
  },
  moreViews: "Plus",
  moreViewsChosen: "Plus : {view}",
  viewCount: {
    one: "{count} conversation",
    other: "{count} conversations",
  },
  empty: {
    needs_person: {
      title: "Aucun client n’attend de réponse",
      description: "Quand l’assistant transmet une conversation à votre équipe, elle apparaît ici immédiatement.",
    },
    requests: {
      title: "Aucune demande ouverte",
      description: "Banquets, visites de groupe et autres demandes recueillies par l’assistant attendent ici que quelqu’un s’en occupe.",
    },
    mine: {
      title: "Rien ne vous est attribué",
      description: "Les conversations que vous prenez en charge, ou qui vous sont confiées, attendent ici tant qu’elles ont besoin de l’équipe.",
    },
    unassigned: {
      title: "Toutes les conversations sont prises en charge",
      description: "Les conversations qui ont besoin de l’équipe et dont personne ne s’occupe apparaissent ici.",
    },
    all: {
      title: "Aucune conversation pour l’instant",
      description: "Les conversations apparaissent ici dès que des clients écrivent à l’assistant ou l’appellent.",
    },
  },
  showAll: "Voir toutes les conversations",
  loading: "Chargement de la boîte de réception…",
  listLabel: "Liste des conversations",
  searchLabel: "Rechercher dans toutes les conversations",
  searchPlaceholder: "Rechercher : nom, téléphone ou texte",
  filters: {
    open: "Filtres",
    openWithCount: "Filtres ({count})",
    title: "Filtres",
    description: "La période, le statut et les conversations de test s’appliquent à toutes les conversations et à la recherche.",
    show: "Afficher les conversations",
    clear: "Effacer les filtres",
  },
  clearSearch: "Effacer la recherche",
  row: {
    unassigned: "Non attribuée",
    you: "Vous",
    notes: {
      one: "{count} note interne",
      other: "{count} notes internes",
    },
    request: "Demande : {type}",
  },
  assign: {
    open: "Attribuer",
    menuLabel: "Qui prend en charge cette conversation",
    handledBy: "Prise en charge par {name}",
    handledByYou: "Vous la prenez en charge",
    automatically: "Attribuée automatiquement",
    nobody: "Personne ne la prend encore en charge",
    takeIt: "La prendre en charge",
    unassign: "Retirer l’attribution",
    you: "Vous",
    teammate: "Membre de l’équipe",
    waiting: {
      one: "{count} en attente",
      other: "{count} en attente",
    },
    loading: "Chargement de l’équipe…",
    assigned: "{name} prend désormais en charge cette conversation",
    taken: "Vous prenez désormais en charge cette conversation",
    cleared: "Plus personne n’est attribué",
    conflict: "Quelqu’un d’autre vient de changer qui prend en charge cette conversation. Voici la situation actuelle.",
    colleague: "Un collègue prend en charge cette conversation. Demandez à un propriétaire de vous la confier.",
    notMember: "Cette personne ne fait plus partie de l’équipe.",
  },
};
