/** `overviewPhone.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { overviewPhoneEn } from "./overviewPhone.en";

export const overviewPhoneRu: Translation<typeof overviewPhoneEn> = {
  today: {
    title: "Сегодня",
    staffHint: "Ваши разговоры, ожидающие клиенты и записи на сегодня",
  },
  folds: {
    statistics: "Статистика",
    summary: "{label}: {value}",
  },
};
