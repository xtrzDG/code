/** `channelPages.*` texts of the Channels pages on a phone, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { channelPagesEn } from "./channelPages.en";

export const channelPagesFr: Translation<typeof channelPagesEn> = {
  heading: "Configurer",
  back: "Tous les canaux",
  website: {
    title: "Chat du site",
    hint: "Couleur, bouton, code pour votre site et où il peut s’afficher",
  },
  calls: {
    title: "Renvoi d’appel",
    hint: "Les codes qui envoient à l’assistant les appels que vous manquez",
  },
  share: {
    title: "Partager",
    hint: "Liens, code QR et chevalet de table",
  },
  off: {
    website: "Le chat du site est désactivé. Activez-le parmi les canaux pour choisir son apparence et l’ajouter à votre site.",
    calls: "Le canal téléphone n’est pas connecté. Connectez-le parmi les canaux pour obtenir vos codes de renvoi.",
  },
};
