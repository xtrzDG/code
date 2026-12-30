/** `adminSystem.folds.*` texts of the System page's folded rows on a phone, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminSystemFoldsEn } from "./adminSystemFolds.en";

export const adminSystemFoldsFr: Translation<typeof adminSystemFoldsEn> = {
  none: "Aucun",
  live: { one: "{count} actif", other: "{count} actifs" },
  stale: { one: "{count} inactif", other: "{count} inactifs" },
  allClosed: "Tous fermés",
  notClosed: { one: "{count} non fermé", other: "{count} non fermés" },
  due: { one: "{count} à exécuter", other: "{count} à exécuter" },
  deadJobs: { one: "{count} tâche", other: "{count} tâches" },
  noneInError: "Aucun en erreur",
  inError: { one: "{count} en erreur", other: "{count} en erreur" },
  expiring: { one: "{count} jeton bientôt expiré", other: "{count} jetons bientôt expirés" },
  allMatch: "Tout correspond",
  noneOpen: "Aucun ouvert",
  open: { one: "{count} ouvert", other: "{count} ouverts" },
};
