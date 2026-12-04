/** `phoneNumbers.*` texts of a phone number rented from the platform, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { phoneNumbersEn } from "./phoneNumbers.en";

export const phoneNumbersFr: Translation<typeof phoneNumbersEn> = {
  panel: {
    noNumber: "Pas encore de numéro de téléphone pour les appels ? Prenez-en un chez nous : il répond immédiatement avec votre assistant.",
    getNumber: "Obtenir un numéro",
    rentedTitle: "Le numéro que nous vous fournissons",
    monthly: "{price} par mois",
    answering: "Répond avec votre assistant",
    connecting: "Connexion à votre assistant…",
    waitsForPublish: "Ne répond pas encore : publiez votre assistant avec les appels activés, et il répondra sur ce numéro.",
    releasing: "Restitution en cours",
    giveBackHint: "Pour restituer le numéro, déconnectez le canal téléphone. Il n’est plus facturé et retourne à l’opérateur.",
    /** A rented number has no inbox for texts (the platform sets no SMS address on it). */
    callsOnly: "Appels uniquement : les SMS envoyés à ce numéro ne sont pas lus.",
    requestTitle: "Numéro demandé",
    requestText: "Un numéro {type} ({country}). Notre équipe s’en occupe et vous écrit ; cela peut prendre quelques jours ouvrés.",
    requestTextCity: "Un numéro {type} ({country}), près de {city}. Notre équipe s’en occupe et vous écrit ; cela peut prendre quelques jours ouvrés.",
    cancelRequest: "Annuler la demande",
    requestCancelled: "Demande annulée",
    ownerOnly: "Seul un propriétaire peut prendre un numéro.",
    loading: "Chargement de votre numéro de téléphone…",
    disconnectReleases: "{number} retourne définitivement à l’opérateur quand vous déconnectez : il n’est plus facturé, et le même numéro pourrait ne plus être disponible.",
  },
  tunnel: {
    title: "Appels téléphoniques",
    text: "Prenez un numéro chez nous et l’assistant y répondra aux appels, dans la langue de vos clients. Vous pouvez aussi le faire plus tard sur la page Canaux.",
  },
  dialog: {
    title: "Obtenir un numéro de téléphone",
    description: "Un numéro dans le pays de votre choix, facturé chaque mois avec votre formule.",
    country: "Pays",
    countriesNow: "Disponibles immédiatement",
    countriesTeam: "Gérés par notre équipe",
    type: "Type de numéro",
    city: "Ville ou zone",
    cityHint: "Facultatif : nous cherchons des numéros à proximité.",
    search: "Chercher des numéros",
    searching: "Recherche de numéros…",
    close: "Fermer",
  },
  types: {
    local: "géographique",
    mobile: "portable",
    toll_free: "vert",
  },
  typeOptions: {
    local: "Géographique (ligne fixe d’une ville)",
    mobile: "Portable",
    toll_free: "Numéro vert",
  },
  offers: {
    title: "Numéros disponibles immédiatement",
    price: "{price} par mois, quel que soit le numéro",
    none: "Aucun numéro libre de ce type à cet endroit pour le moment. Essayez sans ville, avec un autre type, ou demandez à notre équipe.",
    take: "Prendre",
    takeLabel: "Prendre le {number}",
  },
  confirm: {
    title: "Prendre le {number} ?",
    price: "Il coûte {price} par mois, facturé avec votre formule à partir d’aujourd’hui.",
    channel: "Il devient votre canal téléphone et répond avec votre assistant.",
    giveBack: "Vous pouvez le restituer à tout moment en déconnectant le canal téléphone.",
    callsOnly: "Il ne reçoit que des appels : les SMS qui lui sont envoyés ne sont pas lus.",
    take: "Prendre le numéro",
    back: "Retour à la liste",
    done: "Le {number} est à vous",
  },
  request: {
    requires_documents: "Dans ce pays, l’autorité de régulation demande les documents de votre établissement avant d’attribuer un numéro. Notre équipe s’en occupe avec vous.",
    on_request: "Ici, notre équipe gère manuellement les numéros de ce type.",
    ask: "Demander à notre équipe",
    sent: "Demande envoyée : notre équipe vous écrira",
  },
  refusals: {
    numberTaken: "Quelqu’un vient de prendre ce numéro. Relancez la recherche et choisissez-en un autre.",
    priceChanged: "Le prix de ce type de numéro a changé. Relancez la recherche pour voir le nouveau prix.",
    paymentMethodRequired: "Les numéros sont disponibles avec une formule payante ou une carte enregistrée. Ajoutez une carte ou payez dans Facturation, puis prenez le numéro.",
  },
};
