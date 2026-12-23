/** `leads.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { leadsEn } from "./leads.en";

export const leadsRu: Translation<typeof leadsEn> = {
  loading: "Загружаем заявки…",
  status: {
    new: "Новая",
    in_progress: "В работе",
    won: "Состоялась",
    lost: "Не состоялась",
  },
  type: {
    banquet: "Банкет",
    group: "Группа",
    corporate: "Корпоратив",
    order: "Заказ",
    viewing: "Просмотр",
    otherRequest: "Другая заявка",
  },
  updated: "Статус заявки: «{status}»",
};
