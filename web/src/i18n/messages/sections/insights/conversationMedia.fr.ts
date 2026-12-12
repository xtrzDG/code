/** `conversationMedia.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { conversationMediaEn } from "./conversationMedia.en";

export const conversationMediaFr: Translation<typeof conversationMediaEn> = {
  label: "Pièces jointes",
  kinds: {
    audio: "Message vocal",
    image: "Image",
    location: "Position",
    contact: "Fiche contact",
    sticker: "Autocollant",
    file: "Fichier",
  },
  voice: {
    transcript: "Transcription",
    play: "Lire",
    playLabel: "Lire le message vocal",
    playerLabel: "Message vocal du client",
    playerUnsupported: "Votre navigateur ne peut pas lire l’audio ici.",
    loading: "Chargement…",
    missing: "Ce message vocal n’est plus disponible : il a été supprimé à la fin de la durée de conservation ou avec les données du client.",
    error: "Le message vocal n’a pas pu être chargé. Réessayez dans une minute.",
    retry: "Réessayer",
  },
  photo: {
    alt: "Photo envoyée par le client",
    altWithCaption: "Photo envoyée par le client : {caption}",
    open: "Ouvrir la photo",
    viewerTitle: "Photo du client",
    unavailable: "La photo n’a pas pu être affichée : elle a été supprimée, ou votre session a expiré.",
  },
  place: {
    openMap: "Ouvrir dans les cartes",
    openMapLabel: "Ouvrir dans les cartes : {place} (s’ouvre dans un nouvel onglet)",
    unnamed: "Position partagée",
  },
  deleted: "Le fichier a été supprimé à la fin de la durée de conservation.",
  problems: {
    unsupported_kind: "L’assistant ne peut pas lire ce contenu et a demandé au client d’écrire plutôt.",
    too_large: "Trop volumineux pour être ouvert : le client a été invité à écrire plutôt.",
    too_long: "Trop long pour être transcrit : le client a été invité à écrire plutôt.",
    unavailable: "La messagerie n’avait plus ce fichier : le client a été invité à écrire plutôt.",
    unrecognized_format: "Format que l’assistant ne lit pas : le client a été invité à écrire plutôt.",
    not_understood: "Aucun mot n’a pu être distingué : le client a été invité à écrire plutôt.",
  },
};
