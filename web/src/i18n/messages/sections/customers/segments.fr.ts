/** `segments.*` in French: Customers → Segments (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { segmentsEn } from "./segments.en";

export const segmentsFr: Translation<typeof segmentsEn> = {
  loading: "Chargement des segments…",
  new: "Nouveau segment",
  empty: "Aucun segment pour l’instant",
  emptyDescription: "Enregistrez un groupe de clients, par exemple les habitués qui ne sont pas revenus depuis 60 jours, et téléchargez-le pour une campagne.",
  limit: "Un établissement peut garder 50 segments au maximum. Supprimez-en un pour en enregistrer un autre.",
  members: "Clients",
  noMembers: "Personne ne correspond à ce segment pour le moment.",
  export: "Télécharger le CSV",
  exportHint: "Les clients du segment avec leurs téléphones, canaux, étiquettes et réservations, pour une campagne dans un autre outil.",
  edit: "Modifier",
  delete: "Supprimer",
  deleteTitle: "Supprimer le segment « {name} » ?",
  deleteBody: "Seules les règles enregistrées sont supprimées ; aucun client n’est modifié.",
  deleted: "Segment supprimé",
  saved: "Segment enregistré",
  editor: {
    newTitle: "Nouveau segment",
    editTitle: "Modifier le segment",
    name: "Nom",
    namePlaceholder: "ex. Pas revenus depuis 60 jours",
    rules: "Qui en fait partie",
    rulesHint: "Chaque règle remplie doit être respectée. Les clients bloqués ou dont les données ont été effacées n’en font jamais partie.",
    tag: "Étiquette",
    anyTag: "Toutes les étiquettes",
    lastVisit: "Dernière visite il y a plus de … jours",
    minBookings: "Au moins … réservations",
    maxBookings: "Au plus … réservations",
    vipOnly: "Clients VIP uniquement",
    save: "Enregistrer le segment",
  },
  errors: {
    name: "Donnez un nom au segment (60 caractères au maximum).",
    days: "Les jours doivent être un nombre entier de 1 à 3650.",
    bookings: "Les réservations doivent être un nombre entier de 0 à 10000.",
    minMax: "« Au moins » ne peut pas dépasser « au plus ».",
  },
  preview: {
    counting: "Calcul en cours…",
    count: { one: "{count} client correspond", other: "{count} clients correspondent" },
    atLeast: { one: "Au moins {count} client correspond", other: "Au moins {count} clients correspondent" },
    none: "Personne ne correspond pour l’instant.",
  },
  summary: {
    everyone: "Tous les clients",
    tag: "étiquette « {tag} »",
    lastVisit: { one: "dernière visite il y a plus de {count} jour", other: "dernière visite il y a plus de {count} jours" },
    minBookings: { one: "au moins {count} réservation", other: "au moins {count} réservations" },
    maxBookings: { one: "au plus {count} réservation", other: "au plus {count} réservations" },
    vipOnly: "VIP uniquement",
  },
};
