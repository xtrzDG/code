/** `adminSystem.folds.*` texts of the System page's folded rows on a phone, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminSystemFoldsEn } from "./adminSystemFolds.en";

export const adminSystemFoldsRu: Translation<typeof adminSystemFoldsEn> = {
  none: "Нет",
  live: { one: "{count} активен", few: "{count} активны", many: "{count} активны", other: "{count} активны" },
  stale: { one: "{count} устарел", few: "{count} устарели", many: "{count} устарели", other: "{count} устарели" },
  allClosed: "Все закрыты",
  notClosed: { one: "{count} не закрыт", few: "{count} не закрыты", many: "{count} не закрыты", other: "{count} не закрыты" },
  due: { one: "{count} к выполнению", few: "{count} к выполнению", many: "{count} к выполнению", other: "{count} к выполнению" },
  deadJobs: { one: "{count} задача", few: "{count} задачи", many: "{count} задач", other: "{count} задачи" },
  noneInError: "Ошибок нет",
  inError: { one: "{count} с ошибкой", few: "{count} с ошибкой", many: "{count} с ошибкой", other: "{count} с ошибкой" },
  expiring: {
    one: "{count} токен скоро истечёт",
    few: "{count} токена скоро истекут",
    many: "{count} токенов скоро истекут",
    other: "{count} токена скоро истекут",
  },
  allMatch: "Всё совпадает",
  noneOpen: "Открытых нет",
  open: { one: "{count} открыт", few: "{count} открыты", many: "{count} открыты", other: "{count} открыты" },
};
