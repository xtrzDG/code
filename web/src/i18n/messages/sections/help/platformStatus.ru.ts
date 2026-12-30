/** `platformStatus.*` texts of the public status page and the announcement banner, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { platformStatusEn } from "./platformStatus.en";

export const platformStatusRu: Translation<typeof platformStatusEn> = {
  title: "Статус платформы",
  description: "Работают ли сейчас чаты с клиентами, каналы, звонки и кабинет, и как прошли последние 90 дней.",
  overall: {
    operational: "Всё работает",
    maintenance: "Идут плановые работы",
    degraded: "Некоторые части работают медленнее обычного",
    outage: "Некоторые части сейчас не работают",
    no_data: "Измерений пока нет",
  },
  levels: {
    operational: "Работает",
    maintenance: "Обслуживание",
    degraded: "Медленно",
    outage: "Не работает",
    no_data: "Нет данных",
  },
  components: {
    chat: "Чат на сайте и страница чата",
    meta: "WhatsApp, Instagram и Messenger",
    telegram: "Telegram",
    voice: "Телефонные звонки",
    cabinet: "Кабинет и вход",
    payments: "Платежи и предоплата",
  },
  checkedAt: "Проверено {time}",
  monitoringDelayed: {
    title: "Собственные проверки платформы запаздывают",
    minutesAgo: {
      one: "Последняя проверка была {count} минуту назад.",
      few: "Последняя проверка была {count} минуты назад.",
      many: "Последняя проверка была {count} минут назад.",
      other: "Последняя проверка была {count} минуты назад.",
    },
    at: "Последняя проверка: {time}",
    body: "Пока проверки не наверстают, никто не может ручаться за уровни ниже, поэтому чаты показаны как замедленные.",
  },
  componentsTitle: "Части платформы",
  historyLabel: "{component}: последние 90 дней",
  historyStart: "90 дней назад",
  historyEnd: "Сегодня",
  uptime: {
    one: "{share} без сбоев за {count} день",
    few: "{share} без сбоев за {count} дня",
    many: "{share} без сбоев за {count} дней",
    other: "{share} без сбоев за {count} дня",
  },
  observingSince: "Наблюдаем с {date}",
  noHistory: "Измеренных дней пока нет",
  day: "{day}: {level}",
  announcementLevels: {
    info: "Уведомление",
    maintenance: "Обслуживание",
    degraded: "Замедление",
    outage: "Сбой",
  },
  activeTitle: "Сейчас",
  scheduled: "Запланировано",
  starts: "Начало: {time}",
  since: "С {time}",
  expectedEnd: "Ожидаемое окончание: {time}",
  resolved: "Решено: {time}",
  updated: "Обновлено: {time}",
  affects: "Затрагивает: {components}",
  pastTitle: "Прошлые инциденты",
  pastEmpty: "За последние 90 дней инцидентов не было.",
  unreachable: {
    title: "Не удалось загрузить статус",
    body: "Эта страница сейчас не может связаться с платформой. Если чаты тоже не работают, напишите в поддержку: команда уже в курсе.",
  },
  selfMeasured: "Платформа проверяет себя каждые пять минут; команда добавляет то, что знает.",
  openCabinet: "Открыть кабинет",
  banner: {
    region: "Объявление платформы",
    details: "Подробнее",
    dismiss: "Скрыть",
  },
};
