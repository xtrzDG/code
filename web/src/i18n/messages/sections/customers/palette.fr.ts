/** `palette.*` in French: the command palette (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { paletteEn } from "./palette.en";

export const paletteFr: Translation<typeof paletteEn> = {
  title: "Rechercher et accéder",
  open: "Rechercher",
  openTitle: "Rechercher (Ctrl+K ou ⌘K)",
  placeholder: "Trouver un client, une conversation, une réservation ou une page",
  groups: {
    navigation: "Aller à",
    customers: "Clients",
    conversations: "Conversations",
    bookings: "Réservations",
  },
  searching: "Recherche…",
  noResults: "Aucun résultat pour « {text} ».",
  resultCount: { one: "{count} résultat", other: "{count} résultats" },
  typeMore: "Tapez au moins deux lettres pour chercher des clients, des conversations et des réservations.",
  searchFailed: "La recherche n’a pas répondu ; les pages restent disponibles.",
  keys: "↑ ↓ pour se déplacer · Entrée pour ouvrir · Échap pour fermer",
  unnamed: "Client sans nom",
  conversationDetail: "{channel} · {date}",
  bookingDetail: "{date} · {guests}",
  partySize: { one: "{count} personne", other: "{count} personnes" },
};
