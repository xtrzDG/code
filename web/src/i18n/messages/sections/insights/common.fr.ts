/** `insightsCommon.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { insightsCommonEn } from "./common.en";

export const insightsCommonFr: Translation<typeof insightsCommonEn> = {
  loadingMore: "Chargement…",
  showMore: "Afficher plus",
  includeTest: "Inclure l’activité de test",
  includeTestHint: "Du chat de test et des vérifications",
  testBadge: "Test",
  afterHours: "Hors horaires",
  unknownCustomer: "Client sans nom",
  callPhone: "Appeler le {phone}",
  openConversation: "Ouvrir la conversation",
  noMatchesTitle: "Aucun résultat avec ces filtres",
  noMatchesDescription: "Modifiez ou effacez les filtres pour en voir plus.",
  copy: "Copier",
  copied: "Copié dans le presse-papiers",
  copyFailed: "Impossible de copier. Sélectionnez le texte et copiez-le vous-même.",
  customerMessage: {
    title: "Message pour le client",
    description: "Ici, l’assistant n’envoie pas ce texte de lui-même. Envoyez-le au client sur le canal où vous échangez.",
  },
  channels: {
    phone: "Téléphone",
    whatsapp: "WhatsApp",
    instagram: "Instagram",
    messenger: "Messenger",
    telegram: "Telegram",
    web_chat: "Chat du site",
    viber: "Viber",
    owner_test: "Chat de test",
  },
};
