/** `dataExports.*` texts of the full data export and the CSV buttons, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dataExportsEn } from "./dataExports.en";

export const dataExportsRu: Translation<typeof dataExportsEn> = {
  csv: {
    button: "Выгрузить CSV",
    bookingsHint: "Записи, которые показывают фильтры, в виде таблицы (CSV)",
    inboxLabel: "Выгрузить эти разговоры в CSV",
    inboxHint: "Выбранный вид и канал, со всеми сообщениями",
    tableLabel: "Скачать {table} в CSV",
    saved: "Файл скачан",
    tables: {
      bookings: "Записи",
      leads: "Заявки",
      contacts: "Клиенты",
      conversations: "Разговоры",
      audit_log: "Журнал действий",
    },
  },
  full: {
    title: "Выгрузка ваших данных",
    description:
      "Всё, что хранится по вашему заведению, в одном ZIP-файле: клиенты, разговоры со всеми сообщениями, звонки, записи, заявки, услуги, пропущенные звонки, отзывы и журнал действий — в формате JSON и в виде таблиц (CSV).",
    start: "Подготовить полную выгрузку",
    started: "Выгрузка готовится",
    working: "Готовим архив. Это займёт несколько минут; можно уйти с этой страницы и вернуться позже.",
    history: "Последние выгрузки",
    empty: "Выгрузок пока нет. Подготовьте её, когда понадобится копия ваших данных.",
    requested: "Запрошена {date}",
    readyUntil: "Хранится до {date}",
    download: "Скачать ZIP",
    downloadLabel: "Скачать ZIP выгрузки, запрошенной {date}",
    downloadStarted: "Скачивание началось",
    downloadsLeft: {
      one: "Осталось {count} скачивание из {total}",
      few: "Осталось {count} скачивания из {total}",
      many: "Осталось {count} скачиваний из {total}",
      other: "Осталось {count} скачивания из {total}",
    },
    usedUp: "Эту выгрузку уже скачали три раза. Для новой копии подготовьте новую выгрузку.",
    gone: "Эта выгрузка больше не хранится. Подготовьте новую.",
    sizeKb: "{size} КБ",
    sizeMb: "{size} МБ",
    records: { one: "{count} запись", few: "{count} записи", many: "{count} записей", other: "{count} записи" },
    failed: "Не удалось создать архив. Подготовьте его снова; если не получится, напишите в поддержку.",
    status: {
      queued: "Ожидает",
      running: "Готовится",
      ready: "Готова",
      expired: "Удалена",
      failed: "Ошибка",
    },
    linkNote:
      "Каждое скачивание создаёт одноразовую ссылку, которая действует 10 минут и только для вас. Выгрузку можно скачать три раза в течение суток, и каждый владелец получит уведомление о том, кто её скачал, с какого устройства и адреса.",
    erasedNote: "Клиентов, чьи данные удалены, нет ни в одной выгрузке.",
  },
  tables: {
    title: "Таблицы",
    description:
      "Одна таблица в CSV — для Excel, Numbers или Google Таблиц. Записи и входящие также выгружаются с фильтрами, которые вы там выберете.",
  },
};
