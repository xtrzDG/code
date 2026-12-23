/** `app.*` texts of the installed app and the offline page, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { appEn } from "./app.en";

export const appRu: Translation<typeof appEn> = {
  shortName: "Помощники",
  offlineTitle: "Нет подключения",
  offlineDescription: "Кабинету нужен интернет. Он откроется снова, как только связь вернётся.",
  offlineRetry: "Повторить",
};
