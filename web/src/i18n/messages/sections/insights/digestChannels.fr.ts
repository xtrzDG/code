/** `digestChannels.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { digestChannelsEn } from "./digestChannels.en";

export const digestChannelsFr: Translation<typeof digestChannelsEn> = {
  title: "Où les recevoir",
  email: "Par e-mail",
  emailTo: "À {email}",
  emailMissing: "Vous vous connectez par téléphone : il n’y a donc pas d’adresse e-mail où les envoyer.",
  emailNotReady: "L’e-mail n’est pas disponible pour le moment.",
  push: "Appareils",
  devices: { one: "{count} appareil a les notifications activées", other: "{count} appareils ont les notifications activées" },
  noDevices: "Aucun appareil n’a encore les notifications activées.",
  manageDevices: "Paramètres des notifications",
  telegram: "Telegram",
  telegramHint: "Le rapport complet, envoyé par le bot de la plateforme.",
  telegramChat: "Chat Telegram",
  telegramNoChats: "Reliez d’abord un chat Telegram : Canaux → Notifications du personnel sur Telegram.",
  openChannels: "Ouvrir les canaux",
  telegramNotReady: "Telegram n’est pas disponible pour le moment.",
  whatsapp: "WhatsApp",
  whatsappHint: "Un court résumé avec un lien, envoyé depuis le numéro de la plateforme.",
  whatsappNumber: "Votre numéro WhatsApp",
  whatsappNumberHint: "Avec l’indicatif du pays. Choisir WhatsApp vaut consentement à recevoir ces messages.",
  whatsappNotReady: "Les résumés sur WhatsApp ne sont pas disponibles pour le moment.",
  save: "Enregistrer",
  invalidNumber: "Saisissez le numéro avec l’indicatif du pays, par ex. +33 6 12 34 56 78.",
  refusals: {
    telegramNotAvailable: "Les résumés sur Telegram ne sont pas disponibles pour le moment.",
    telegramChatNotLinked: "Ce chat n’est plus relié à cet établissement. Choisissez-en un autre ou reliez-le de nouveau.",
    whatsappNotAvailable: "Les résumés sur WhatsApp ne sont pas disponibles pour le moment.",
    whatsappNumberMissing: "Saisissez le numéro WhatsApp qui recevra les résumés.",
  },
};
