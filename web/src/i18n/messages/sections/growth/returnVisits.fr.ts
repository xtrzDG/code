/** `returnVisits.*` in French: Bookings → Return visits (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { returnVisitsEn } from "./returnVisits.en";

export const returnVisitsFr: Translation<typeof returnVisitsEn> = {
  loading: "Chargement des visites de retour…",
  rules: {
    rebook: "Une invitation à revenir",
    recall: "Un rappel de contrôle à prévoir",
    pre_arrival: "Un message avant l’arrivée",
  },
  ruleHints: {
    rebook: "Envoyée le nombre de jours choisi après la dernière visite d’un client, sauf s’il a déjà réservé à nouveau.",
    recall: "Envoyé le nombre de jours choisi après la dernière visite, pour un contrôle ou un entretien régulier.",
    pre_arrival: "Envoyé le nombre de jours choisi avant le début d’une réservation, avec un rappel de la date.",
  },
  settings: {
    title: "Messages de visite de retour",
    description: "Un message pour faire revenir les clients, dans le chat où ils ont réservé et dans leur langue. Rien n’est envoyé tant que vous ne l’activez pas.",
    toggle: "Envoyer des messages de visite de retour",
    rule: "Que faut-il envoyer ?",
    daysAfter: "Jours après la dernière visite",
    daysBefore: "Jours avant l’arrivée",
    suggested: {
      one: "Habituel pour votre type d’établissement : « {rule} » après {count} jour.",
      other: "Habituel pour votre type d’établissement : « {rule} » après {count} jours.",
    },
    suggestedBefore: {
      one: "Habituel pour votre type d’établissement : « {rule} » {count} jour avant.",
      other: "Habituel pour votre type d’établissement : « {rule} » {count} jours avant.",
    },
    useSuggested: "L’utiliser",
    audience: "Qui peut le recevoir",
    audiences: {
      all_customers: "Tous les clients trouvés par la règle",
      segment: "Uniquement les clients d’un segment",
    },
    segment: "Segment de clients",
    chooseSegment: "Choisir un segment",
    noSegments: "Aucun segment enregistré pour l’instant.",
    toSegments: "Créez-en un dans Clients → Segments",
    cap: "Maximum par mois",
    capHint: "Une fois ce nombre atteint, les messages s’arrêtent pour le reste du mois.",
    monthSent: { one: "{count} message envoyé ce mois-ci, sur {cap}", other: "{count} messages envoyés ce mois-ci, sur {cap}" },
    consent:
      "Les invitations ne vont qu’aux clients qui ont accepté les messages marketing (Clients → un client → Messages marketing), et uniquement dans le chat où ils ont réservé. Les réservations faites par téléphone ou dans le chat du site n’en reçoivent pas.",
    honours:
      "Les clients qui ont écrit STOP, qui figurent sur la liste « ne pas contacter » ou qui sont bloqués ne le reçoivent jamais. Un client reçoit au maximum un tel message toutes les deux semaines, et aucun après avoir réservé à nouveau.",
    whatsapp:
      "Sur WhatsApp, un client qui n’a pas écrit depuis 24 heures reçoit le modèle approuvé par la plateforme pour les invitations et les rappels ; un message avant l’arrivée attend une conversation ouverte.",
    save: "Enregistrer",
    saved: "Les messages de visite de retour sont enregistrés",
    errors: {
      days: "Les jours sont un nombre entier de 1 à 730.",
      cap: "Le plafond mensuel est un nombre entier de 1 à 2000.",
      segment: "Choisissez un segment, ou écrivez à tous les clients trouvés par la règle.",
    },
  },
  recent: {
    title: "Les 30 derniers jours",
    sent: "Envoyés",
    booked: "Ont réservé à nouveau",
    skipped: "Non envoyés",
  },
  preview: {
    title: "Message reçu par les clients",
    description: "Le message dans chaque langue de votre établissement. Les dates qu’il contient sont propres à chaque client.",
  },
  messages: {
    title: "Derniers messages",
    description: "Qui a reçu un message et qui a réservé à nouveau ensuite.",
    empty: "Aucun message pour l’instant",
    emptyDescription: "Quand les messages sont activés, une vérification horaire écrit aux clients concernés.",
    customer: "Client",
    status: {
      sent: "Envoyé",
      booked: "A réservé à nouveau",
      skipped: "Non envoyé",
    },
    skipReasons: {
      opted_out: "il a demandé à ne pas recevoir de messages",
      no_contact: "le client est inconnu ou effacé",
      no_channel: "le chat où il a réservé ne permet pas cet envoi",
      window_closed: "la fenêtre de 24 heures est fermée et il n’y a pas de modèle",
    },
    notSentBecause: "Non envoyé : {reason}",
    sentAt: "Envoyé {time}",
    bookedAt: "Réservé {time}",
    openConversation: "Ouvrir la conversation",
  },
};
