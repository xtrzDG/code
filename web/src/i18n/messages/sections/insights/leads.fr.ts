/** `leads.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { leadsEn } from "./leads.en";

export const leadsFr: Translation<typeof leadsEn> = {
  loading: "Chargement des demandes…",
  status: {
    new: "Nouvelle",
    in_progress: "En cours",
    won: "Gagnée",
    lost: "Perdue",
  },
  type: {
    banquet: "Réception",
    group: "Groupe",
    corporate: "Événement d’entreprise",
    order: "Commande",
    viewing: "Visite",
    otherRequest: "Autre demande",
  },
  updated: "Demande passée à « {status} »",
};
