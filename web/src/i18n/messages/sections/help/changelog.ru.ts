/** `changelog.*` texts of "What's new", in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { changelogEn } from "./changelog.en";

export const changelogRu: Translation<typeof changelogEn> = {
  title: "Что нового",
  description: "Последние изменения в кабинете, сначала новые.",
  newBadge: "Новое",
  emptyTitle: "Пока нет новостей",
  emptyDescription: "Здесь будут изменения в кабинете, сначала новые.",
};
