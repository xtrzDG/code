/** `workspaceCommon.*` texts shared by channels, billing, settings and the admin, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { workspaceCommonEn } from "./common.en";

export const workspaceCommonFr: Translation<typeof workspaceCommonEn> = {
  copy: "Copier",
  copied: "Copié",
  copyFailed: "Impossible de copier. Sélectionnez le texte et copiez-le vous-même.",
  ownerOnlyChange: "Seul le propriétaire peut modifier ceci. Vous pouvez tout de même consulter.",
  ownerOnlyTitle: "Réservé au propriétaire",
  ownerOnlyDescription: "Seul le propriétaire de l’établissement peut voir cette partie.",
  loadMore: "Afficher plus",
  usage: {
    notIncluded: "Non inclus",
  },
  plans: {
    chat: "Forfait Small",
    voice_and_chat: "Forfait Medium",
    plus: "Forfait Large",
  },
};
