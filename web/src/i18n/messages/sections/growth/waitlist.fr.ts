/** `waitlist.*` in French: Bookings → Waitlist (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { waitlistEn } from "./waitlist.en";

export const waitlistFr: Translation<typeof waitlistEn> = {
  loading: "Chargement de la liste d’attente…",
  filters: {
    label: "Quelles inscriptions",
    active: "En attente",
    booked: "Réservées",
    ended: "Terminées",
  },
  empty: {
    active: "Personne n’attend",
    activeDescription:
      "Quand une journée est complète, l’assistant propose au client de s’inscrire sur la liste d’attente. Une place libérée par une annulation ou un déplacement est proposée au premier à qui elle convient.",
    booked: "Aucune réservation issue de la liste d’attente pour l’instant",
    bookedDescription: "Les clients qui ont accepté une place libérée apparaissent ici avec leur réservation.",
    ended: "Rien n’est encore terminé",
    endedDescription: "Une inscription se termine quand le client refuse, ne répond pas à temps ou quand la journée est passée.",
  },
  customer: "Client",
  wants: "Souhaite le {date}",
  window: {
    any: "à toute heure",
    between: "{from}–{to}",
    from: "à partir de {from}",
    until: "jusqu’à {to}",
  },
  nights: { one: "{count} nuit", other: "{count} nuits" },
  status: {
    waiting: "En attente",
    offered: "Place réservée pour lui",
    booked: "Réservé",
    expired: "Terminée",
  },
  endReasons: {
    declined: "A refusé la place",
    no_answer: "N’a pas répondu à temps",
    date_passed: "La journée est passée",
    unreachable: "Injoignable",
    removed: "Retiré de la liste",
  },
  offer: {
    held: "Gardée pour lui : {place}, {time}",
    heldNoPlace: "Gardée pour lui : {time}",
    until: "Jusqu’à {time}",
    minutesLeft: { one: "Encore {count} minute", other: "Encore {count} minutes" },
    answerDue: "En attente de réponse",
  },
  offerCount: { one: "Place proposée {count} fois", other: "Place proposée {count} fois" },
  joined: "Inscrit {time}",
  booked: "Réservé {time}",
  ended: "Terminée {time}",
  openConversation: "Ouvrir la conversation",
  remove: "Retirer de la liste",
  removeTitle: "Retirer {name} de la liste d’attente ?",
  removeBody: "Aucune place libérée ne lui sera proposée. Une place gardée pour lui en ce moment passe au suivant sur la liste.",
  removeConfirm: "Retirer de la liste",
  removed: "Retiré de la liste d’attente",
  timeZone: "Les heures sont indiquées dans le fuseau {timezone}.",
  settings: {
    title: "Paramètres de la liste d’attente",
    description:
      "Une réservation annulée ou déplacée libère une place : elle est gardée pour le premier client à qui elle convient et lui est proposée sur son canal et dans sa langue. Un « oui » la réserve.",
    toggle: "Tenir une liste d’attente",
    off: "L’assistant ne propose pas la liste d’attente. Les clients déjà inscrits y restent jusqu’à leur journée.",
    hold: "Garder une place libérée pendant",
    holdHint: "Sans réponse dans ce délai, la place passe au suivant sur la liste.",
    holdOption: { one: "{count} min", other: "{count} min" },
    save: "Enregistrer",
    saved: "Les paramètres de la liste d’attente sont enregistrés",
    ownersOnly: "Seul un propriétaire peut modifier ces paramètres.",
  },
};
