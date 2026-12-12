/** `tunnelOffer.*` texts of the offer, hours and bookings steps, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { tunnelOfferEn } from "./tunnelOffer.en";

export const tunnelOfferFr: Translation<typeof tunnelOfferEn> = {
  offer: {
    title: "Que proposez-vous ?",
    text: "Ajoutez ce que vous vendez, avec les prix. L’assistant n’annonce que ce qui figure ici.",
    importFrom: "Importer depuis un site ou un menu",
    sourcesLabel: "Comment les ajouter",
    sources: {
      type: "Les saisir",
      website: "Depuis votre site",
      menu: "Depuis une photo ou un fichier de la carte",
    },
    tableLabel: "Votre offre",
    name: "Nom",
    namePlaceholder: "Ce que les clients peuvent commander ou réserver",
    price: "Prix, {currency}",
    pricePlaceholder: "0",
    suggestion: "Suggestion",
    suggestionsHint: "Les lignes suggérées ne sont enregistrées qu’une fois que vous leur donnez un prix. Supprimez celles que vous ne proposez pas.",
    addRow: "Ajouter une ligne",
    removeRow: "Supprimer {name}",
    removeEmpty: "Supprimer cette ligne",
    rowMenu: "Plus pour {name}",
    rowSaving: "Enregistrement…",
    rowSaved: "Enregistré",
    rowFailed: "Non enregistré",
    priced: {
      one: "{count} élément avec prix",
      other: "{count} éléments avec prix",
    },
    importedTitle: {
      one: "{count} élément ajouté depuis votre import",
      other: "{count} éléments ajoutés depuis votre import",
    },
    importHint: "Nous le lisons et vous montrons ce que nous avons trouvé. Rien n’est enregistré avant votre vérification.",
  },
  hours: {
    title: "Vos horaires d’ouverture",
    text: "Nous avons proposé les horaires habituels pour votre type d’établissement. Modifiez ce qui diffère.",
    hoursLabel: "Horaires d’ouverture",
    bookingsTitle: "Comment fonctionnent les réservations ?",
    slot: "Une visite dure",
    partySize: "Nombre maximal de personnes par réservation",
    notice: "Réserver au moins",
    noticeNone: "Aucun délai nécessaire",
    cancellation: "Règle d’annulation",
    cancellationHint: "Les clients l’entendent quand ils réservent ou annulent.",
    resourceTitle: "Ce que réservent les clients",
    resourceHint: "Vous pourrez en ajouter d’autres plus tard dans Assistant → Connaissances.",
    resourceName: "Nom",
    resourceCount: "Combien",
    resourceCapacity: "Personnes par unité",
    minutes: {
      one: "{count} min",
      other: "{count} min",
    },
    hoursCount: {
      one: "{count} heure",
      other: "{count} heures",
    },
    noticeHours: {
      one: "{count} heure à l’avance",
      other: "{count} heures à l’avance",
    },
    noticeDays: {
      one: "{count} jour à l’avance",
      other: "{count} jours à l’avance",
    },
    noticeMinutes: {
      one: "{count} minute à l’avance",
      other: "{count} minutes à l’avance",
    },
    errors: {
      noHours: "Ouvrez au moins un jour.",
      partySize: "Saisissez un nombre entier à partir de 1.",
      resourceName: "Nommez ce que réservent les clients.",
      capacity: "Saisissez un nombre entier à partir de 1.",
      unitCount: "Saisissez un nombre entier à partir de 1.",
    },
  },
};
