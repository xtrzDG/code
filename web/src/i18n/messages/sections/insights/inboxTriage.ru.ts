/** `inboxTriage.*` in Russian: density, keys and bulk actions in the inbox (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { inboxTriageEn } from "./inboxTriage.en";

export const inboxTriageRu: Translation<typeof inboxTriageEn> = {
  density: {
    label: "Строки",
    comfortable: "Свободно",
    compact: "Компактно",
  },
  resize: {
    label: "Ширина списка разговоров",
    hint: "Перетащите или используйте стрелки. Двойной щелчок возвращает обычную ширину.",
  },
  keys: {
    open: "Сочетания клавиш",
    title: "Сочетания клавиш",
    description: "Работайте со списком без мыши. Клавиши действуют, когда вы ничего не печатаете.",
    listHint: "J и K — перемещение по списку, E — отметить решённым, A — взять разговор себе, X — выбрать его, вопросительный знак — показать все клавиши.",
    resolveNote: "Решено: разговор, где нужен человек, возвращается помощнику, а открытая заявка отмечается как состоявшаяся. Отменить можно в сообщении, которое появится следом.",
    actions: {
      next: "Следующий разговор",
      previous: "Предыдущий разговор",
      open: "Открыть разговор",
      resolve: "Отметить решённым",
      assign: "Взять себе: отвечаете вы",
      select: "Выбрать для массового действия",
      search: "Поиск",
      help: "Показать эти клавиши",
      clear: "Снять выделение",
    },
  },
  select: {
    row: "Выбрать разговор с {name}",
    all: "Выбрать все разговоры, где есть что решать",
    count: {
      one: "Выбрано: {count}",
      few: "Выбрано: {count}",
      many: "Выбрано: {count}",
      other: "Выбрано: {count}",
    },
    resolve: "Отметить решёнными",
    clear: "Снять выделение",
  },
  resolved: {
    one: "{count} разговор решён",
    few: "{count} разговора решены",
    many: "{count} разговоров решено",
    other: "{count} разговора решено",
  },
  resolvedPartly: "Решено {done} из {total}. Остальные кто-то изменил чуть раньше; список показывает, как обстоят дела сейчас.",
  undone: "Всё вернулось как было",
  undonePartly: "Некоторые не удалось вернуть: их кто-то изменил тем временем. Список показывает, как обстоят дела сейчас.",
  nothingToResolve: "В этом разговоре ничего не ждёт: нет ни запроса на человека, ни открытой заявки.",
  alreadyYours: "Вы уже отвечаете за этот разговор.",
  age: {
    now: "сейчас",
    minutes: "{count} мин",
    hours: "{count} ч",
    days: "{count} дн.",
  },
  details: {
    source: "Откуда",
    assignee: "Отвечает",
    lastMessage: "Последнее сообщение",
  },
};
