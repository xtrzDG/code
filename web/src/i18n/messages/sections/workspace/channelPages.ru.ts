/** `channelPages.*` texts of the Channels pages on a phone, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { channelPagesEn } from "./channelPages.en";

export const channelPagesRu: Translation<typeof channelPagesEn> = {
  heading: "Настройка",
  back: "Все каналы",
  website: {
    title: "Чат на сайте",
    hint: "Цвет, кнопка, код для сайта и где чат может появляться",
  },
  calls: {
    title: "Переадресация звонков",
    hint: "Коды, которые направляют пропущенные звонки помощнику",
  },
  share: {
    title: "Поделиться",
    hint: "Ссылки, QR-код и табличка на стол",
  },
  off: {
    website: "Чат на сайте выключен. Включите его среди каналов, чтобы выбрать вид и разместить на сайте.",
    calls: "Телефонный канал не подключён. Подключите его среди каналов, чтобы получить коды переадресации.",
  },
};
