/** `dataTasks.*` texts of the admin's post-deploy data tasks card, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dataTasksEn } from "./dataTasks.en";

export const dataTasksFr: Translation<typeof dataTasksEn> = {
  title: "Tâches de données après un déploiement",
  description: {
    one: "Migrations de documents et remplissages de colonnes de recherche que le processus de traitement par lots exécute seul, par lots de {size} ligne. La version suivante n’est promue qu’une fois toutes les tâches terminées.",
    other: "Migrations de documents et remplissages de colonnes de recherche que le processus de traitement par lots exécute seul, par lots de {size} lignes. La version suivante n’est promue qu’une fois toutes les tâches terminées.",
  },
  open: {
    one: "{count} tâche en cours",
    other: "{count} tâches en cours",
  },
  allDone: "Toutes les tâches sont terminées",
  failed: "{count} en échec",
  stalled: "{count} bloquées depuis plus d’un jour",
  settled: "Aucun processus d’une autre version ne tourne : les tâches s’exécutent maintenant.",
  waiting: "En attente de l’arrêt des processus de {releases} (environ {time}).",
  waitingUnnamed: "En attente de l’arrêt des processus d’une version sans nom (environ {time}).",
  none: "Cette version n’a aucune tâche de données.",
  openCaption: "Tâches de données en cours",
  doneCaption: "Tâches de données terminées",
  showDone: {
    one: "Afficher {count} tâche terminée",
    other: "Afficher {count} tâches terminées",
  },
  hideDone: "Masquer les tâches terminées",
  columns: {
    task: "Tâche",
    status: "Statut",
    progress: "Avancement",
    when: "Quand",
    actions: "Actions possibles",
  },
  kinds: {
    migrate_documents: "Réécrire les documents en version {version}",
    backfill_lookup: "Remplir la colonne de recherche",
  },
  statuses: {
    pending: "En attente",
    running: "En cours",
    done: "Terminée",
    failed: "En échec",
  },
  lists: {
    customers: "Liste des clients",
    knowledge: "Liste des connaissances",
  },
  holdsBack: "Retient : {lists}",
  rows: { one: "{scanned} ligne sur environ {estimate}", other: "{scanned} lignes sur environ {estimate}" },
  rowsUnknown: { one: "{scanned} ligne examinée", other: "{scanned} lignes examinées" },
  changed: { one: "{count} modifiées, {batches} lot", other: "{count} modifiées, {batches} lots" },
  failedRows: { one: "{count} ligne n’a pas pu être mise à niveau : {keys}", other: "{count} lignes n’ont pas pu être mises à niveau : {keys}" },
  dueSince: "Due depuis {time}",
  doneAt: "Terminée {time}",
  lastBatch: "Dernier lot {time}",
  isStalled: "Bloquée",
  retry: "Reparcourir",
  retried: "La tâche reparcourt sa table.",
  indexing: {
    title: "Mise à jour de la recherche",
    body: "Certaines entrées anciennes peuvent manquer dans cette liste pendant quelques minutes.",
  },
};
