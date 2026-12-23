/** `adminReplySpeed.*` texts of the reply-speed card on the platform admin's client page, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminReplySpeedEn } from "./adminReplySpeed.en";

export const adminReplySpeedRu: Translation<typeof adminReplySpeedEn> = {
  title: "Скорость ответа, 7 дней",
  description: "Сколько ждали клиенты — от первого сообщения без ответа до ответа помощника.",
  median: "Обычное ожидание (медиана)",
  p95: "19 из 20 ответов — в пределах",
  replies: "Измерено ответов",
  slowNote: "Больше одного ответа из двадцати занимали дольше 15 секунд. Проверьте поставщика модели и инструменты заведения.",
  empty: "За последние 7 дней измеренных ответов нет. Измеряются ответы в чатах; звонки и тестовый чат — нет.",
  tableCaption: "Скорость ответа по каналам",
  channel: "Канал",
  channelReplies: "Ответы",
  channelMedian: "Медиана",
  channelP95: "95%",
  seconds: "{value} с",
  minutes: "{value} мин",
  issueLabel: "Медленные ответы",
  fold: "Медиана {wait}",
};
