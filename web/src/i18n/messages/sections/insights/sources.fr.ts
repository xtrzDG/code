/** `sources.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { sourcesEn } from "./sources.en";

export const sourcesFr: Translation<typeof sourcesEn> = {
  title: "D’où viennent les clients",
  description: "Conversations, réservations et leur valeur par lien, code QR, annonce et ligne téléphonique.",
  periodLabel: "Période",
  periods: {
    "7d": "7 jours",
    "30d": "30 jours",
    "90d": "90 jours",
  },
  caption: "Clients par provenance, {range}",
  columns: {
    source: "Provenance",
    conversations: "Conversations",
    bookings: "Réservations",
    requests: "Demandes",
    value: "Valeur",
  },
  untagged: "Sans étiquette",
  other: { one: "{count} autre étiquette", other: "{count} autres étiquettes" },
  phone: "Appel au {number}",
  ad: "Annonce",
  adWithId: "Annonce {id}",
  total: "Total",
  noValue: "—",
  share: "{percent} des conversations",
  empty: {
    title: "Aucune conversation sur cette période",
    description: "Les provenances apparaissent au fil des messages et des appels des clients.",
  },
  tagHint: "Donnez à chaque lien et code QR sa propre étiquette dans Canaux → Partager : il apparaîtra ici sur sa propre ligne.",
  tagLink: "Étiqueter vos liens",
  loading: "Chargement des provenances…",
};
