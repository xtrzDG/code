/** `dpaNotice.*` texts of the new data processing agreement banner, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dpaNoticeEn } from "./dpaNotice.en";

export const dpaNoticeFr: Translation<typeof dpaNoticeEn> = {
  label: "Nouvel accord de traitement des données",
  title: "L’accord de traitement des données a une nouvelle version ({version})",
  due: "Elle remplace la version que vous avez acceptée. Lisez-la et acceptez-la d’ici le {date} : appliquer des modifications à l’assistant nécessite la version en vigueur.",
  overdue:
    "Elle remplace la version que vous avez acceptée et devait être acceptée au plus tard le {date} : lisez-la et acceptez-la maintenant, car appliquer des modifications à l’assistant nécessite la version en vigueur.",
  action: "Lire et accepter",
};
