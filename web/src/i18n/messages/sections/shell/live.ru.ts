/** `live.*` texts of the live cabinet, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { liveEn } from "./live.en";

export const liveRu: Translation<typeof liveEn> = {
  status: {
    live: "В реальном времени",
    connecting: "Подключаемся…",
    reconnecting: "Переподключаемся…",
    paused: "Обновления в реальном времени на паузе",
  },
  updatedJustNow: "Обновлено только что",
  updatedMinutesAgo: {
    one: "Обновлено {count} минуту назад",
    few: "Обновлено {count} минуты назад",
    many: "Обновлено {count} минут назад",
    other: "Обновлено {count} минуты назад",
  },
  updatedAt: "Обновлено в {time}",
  updating: "Обновляем…",
  liveHint: "Страница обновляется сама, когда клиенты пишут, записываются или им нужен человек.",
  reconnectingHint: "Соединение прервалось, и мы пытаемся восстановить его. Можно попробовать и сейчас.",
  reconnect: "Попробовать сейчас",
  needsPersonTitle: "Клиенту нужен человек",
  needsPersonOpen: "Открыть",
  sound: "Звук, когда нужен человек",
  soundHint: "Короткий звук на этом устройстве, когда разговор передают вашей команде.",
};
