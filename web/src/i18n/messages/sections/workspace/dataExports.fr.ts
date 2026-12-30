/** `dataExports.*` texts of the full data export and the CSV buttons, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dataExportsEn } from "./dataExports.en";

export const dataExportsFr: Translation<typeof dataExportsEn> = {
  csv: {
    button: "Exporter en CSV",
    bookingsHint: "Les réservations affichées par les filtres, sous forme de tableur (CSV)",
    inboxLabel: "Exporter ces conversations en CSV",
    inboxHint: "La vue et le canal choisis, avec tous les messages",
    tableLabel: "Télécharger {table} en CSV",
    saved: "Le fichier est téléchargé",
    tables: {
      bookings: "Réservations",
      leads: "Demandes",
      contacts: "Clients",
      conversations: "Conversations",
      audit_log: "Journal d’audit",
    },
  },
  full: {
    title: "Exporter vos données",
    description:
      "Tout ce qui est conservé pour votre établissement dans un seul fichier ZIP : clients, conversations avec chaque message, appels, réservations, demandes, prestations, appels manqués, avis et journal d’audit, en JSON et sous forme de tableurs (CSV).",
    start: "Préparer un export complet",
    started: "L’export est en préparation",
    working: "Préparation de l’archive en cours. Cela prend quelques minutes ; vous pouvez quitter cette page et revenir plus tard.",
    history: "Exports récents",
    empty: "Aucun export pour l’instant. Préparez-en un quand vous avez besoin d’une copie de vos données.",
    requested: "Demandé le {date}",
    readyUntil: "Conservé jusqu’au {date}",
    download: "Télécharger le ZIP",
    downloadLabel: "Télécharger le ZIP de l’export demandé le {date}",
    downloadStarted: "Le téléchargement a commencé",
    downloadsLeft: { one: "Il reste {count} téléchargement sur {total}", other: "Il reste {count} téléchargements sur {total}" },
    usedUp: "Cet export a été téléchargé trois fois. Préparez-en un nouveau pour une autre copie.",
    gone: "Cet export n’est plus conservé. Préparez-en un nouveau.",
    sizeKb: "{size} Ko",
    sizeMb: "{size} Mo",
    records: { one: "{count} enregistrement", other: "{count} enregistrements" },
    failed: "L’archive n’a pas pu être créée. Préparez-la de nouveau ; si cela échoue encore, écrivez au support.",
    status: {
      queued: "En attente",
      running: "En préparation",
      ready: "Prêt",
      expired: "Supprimé",
      failed: "Échec",
    },
    linkNote:
      "Chaque téléchargement crée un lien à usage unique, valable 10 minutes et pour vous seul. Un export peut être téléchargé trois fois dans la journée, et chaque propriétaire est informé de qui l’a téléchargé, depuis quel appareil et quelle adresse.",
    erasedNote: "Les clients dont les données ont été effacées ne figurent dans aucun export.",
  },
  tables: {
    title: "Tableaux au format tableur",
    description:
      "Un tableau en CSV, pour Excel, Numbers ou Google Sheets. Les réservations et la boîte de réception s’exportent aussi avec les filtres que vous y choisissez.",
  },
};
