/** `overviewPhone.*` in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { overviewPhoneEn } from "./overviewPhone.en";

export const overviewPhoneEs: Translation<typeof overviewPhoneEn> = {
  today: {
    title: "Hoy",
    staffHint: "Tus conversaciones, los clientes que esperan y las reservas de hoy",
  },
  folds: {
    statistics: "Estadísticas",
    summary: "{label}: {value}",
  },
};
