/** `sources.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { sourcesEn } from "./sources.en";

export const sourcesRu: Translation<typeof sourcesEn> = {
  title: "Откуда пришли клиенты",
  description: "Разговоры, записи и их сумма по каждой ссылке, QR-коду, объявлению и телефонной линии.",
  periodLabel: "Период",
  periods: {
    "7d": "7 дней",
    "30d": "30 дней",
    "90d": "90 дней",
  },
  caption: "Клиенты по источникам, {range}",
  columns: {
    source: "Источник",
    conversations: "Разговоры",
    bookings: "Записи",
    requests: "Заявки",
    value: "Сумма",
  },
  untagged: "Без метки",
  other: { one: "ещё {count} метка", few: "ещё {count} метки", many: "ещё {count} меток", other: "ещё {count} метки" },
  phone: "Звонок на {number}",
  ad: "Объявление",
  adWithId: "Объявление {id}",
  total: "Итого",
  noValue: "—",
  share: "{percent} разговоров",
  empty: {
    title: "За этот период разговоров нет",
    description: "Источники появляются, когда клиенты пишут и звонят.",
  },
  tagHint: "Дайте каждой ссылке и QR-коду свою метку в разделе «Каналы → Поделиться» — и здесь у каждой будет своя строка.",
  tagLink: "Пометить ссылки",
  loading: "Загружаем источники…",
};
