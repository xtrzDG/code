/** `changelog.*` texts of "What's new", in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { changelogEn } from "./changelog.en";

export const changelogFr: Translation<typeof changelogEn> = {
  title: "Nouveautés",
  description: "Les dernières modifications de votre espace, de la plus récente à la plus ancienne.",
  newBadge: "Nouveau",
  emptyTitle: "Aucune nouveauté à afficher",
  emptyDescription: "Les modifications de votre espace s’afficheront ici, de la plus récente à la plus ancienne.",
};
