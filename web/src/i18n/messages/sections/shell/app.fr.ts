/** `app.*` texts of the installed app and the offline page, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { appEn } from "./app.en";

export const appFr: Translation<typeof appEn> = {
  shortName: "Mes assistants",
  offlineTitle: "Pas de connexion internet",
  offlineDescription: "Votre espace a besoin d’internet. Il se rouvre dès que la connexion revient.",
  offlineRetry: "Réessayer",
};
