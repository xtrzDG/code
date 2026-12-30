/** `dpaNotice.*` texts of the new data processing agreement banner, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dpaNoticeEn } from "./dpaNotice.en";

export const dpaNoticeRu: Translation<typeof dpaNoticeEn> = {
  label: "Новое соглашение об обработке данных",
  title: "Вышла новая версия ({version}) соглашения об обработке данных",
  due: "Она заменяет принятую вами версию. Прочитайте и примите её до {date}: чтобы применять изменения к помощнику, нужна действующая версия.",
  overdue:
    "Она заменяет принятую вами версию, и принять её нужно было до {date}: чтобы применять изменения к помощнику, нужна действующая версия, поэтому прочитайте и примите её сейчас.",
  action: "Прочитать и принять",
};
