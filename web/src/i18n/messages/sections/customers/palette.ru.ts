/** `palette.*` in Russian: the command palette (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { paletteEn } from "./palette.en";

export const paletteRu: Translation<typeof paletteEn> = {
  title: "Поиск и переход",
  open: "Поиск",
  openTitle: "Поиск (Ctrl+K или ⌘K)",
  placeholder: "Найти клиента, разговор, запись или страницу",
  groups: {
    navigation: "Перейти",
    customers: "Клиенты",
    conversations: "Разговоры",
    bookings: "Записи",
  },
  searching: "Ищем…",
  noResults: "По запросу «{text}» ничего не найдено.",
  resultCount: {
    one: "{count} результат",
    few: "{count} результата",
    many: "{count} результатов",
    other: "{count} результата",
  },
  typeMore: "Введите хотя бы две буквы, чтобы искать клиентов, разговоры и записи.",
  searchFailed: "Поиск не сработал, но страницы по-прежнему доступны.",
  keys: "↑ ↓ — перемещение · Enter — открыть · Esc — закрыть",
  unnamed: "Клиент без имени",
  conversationDetail: "{channel} · {date}",
  bookingDetail: "{date} · {guests}",
  partySize: {
    one: "{count} гость",
    few: "{count} гостя",
    many: "{count} гостей",
    other: "{count} гостя",
  },
};
