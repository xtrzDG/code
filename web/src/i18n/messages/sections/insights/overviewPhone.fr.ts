/** `overviewPhone.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { overviewPhoneEn } from "./overviewPhone.en";

export const overviewPhoneFr: Translation<typeof overviewPhoneEn> = {
  today: {
    title: "Aujourd’hui",
    staffHint: "Vos conversations, les clients en attente et les réservations du jour",
  },
  folds: {
    statistics: "Statistiques",
    summary: "{label} : {value}",
  },
};
