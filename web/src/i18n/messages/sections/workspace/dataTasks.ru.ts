/** `dataTasks.*` texts of the admin's post-deploy data tasks card, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dataTasksEn } from "./dataTasks.en";

export const dataTasksRu: Translation<typeof dataTasksEn> = {
  title: "Задачи по данным после деплоя",
  description: {
    one: "Миграции документов и заполнение поисковых колонок, которые пакетный воркер выполняет сам, пачками по {size} строке. Следующий релиз продвигается, только когда все задачи выполнены.",
    few: "Миграции документов и заполнение поисковых колонок, которые пакетный воркер выполняет сам, пачками по {size} строки. Следующий релиз продвигается, только когда все задачи выполнены.",
    many: "Миграции документов и заполнение поисковых колонок, которые пакетный воркер выполняет сам, пачками по {size} строк. Следующий релиз продвигается, только когда все задачи выполнены.",
    other: "Миграции документов и заполнение поисковых колонок, которые пакетный воркер выполняет сам, пачками по {size} строки. Следующий релиз продвигается, только когда все задачи выполнены.",
  },
  open: {
    one: "Открыта {count} задача",
    few: "Открыто {count} задачи",
    many: "Открыто {count} задач",
    other: "Открыто {count} задачи",
  },
  allDone: "Все задачи выполнены",
  failed: "Со сбоем: {count}",
  stalled: "Застряли больше суток: {count}",
  settled: "Воркеры других релизов не работают: задачи выполняются сейчас.",
  waiting: "Ждём, пока остановятся воркеры {releases} (примерно {time}).",
  waitingUnnamed: "Ждём, пока остановятся воркеры безымянного релиза (примерно {time}).",
  none: "У этого релиза нет задач по данным.",
  openCaption: "Открытые задачи по данным",
  doneCaption: "Выполненные задачи по данным",
  showDone: {
    one: "Показать {count} выполненную задачу",
    few: "Показать {count} выполненные задачи",
    many: "Показать {count} выполненных задач",
    other: "Показать {count} выполненной задачи",
  },
  hideDone: "Скрыть выполненные задачи",
  columns: {
    task: "Задача",
    status: "Статус",
    progress: "Прогресс",
    when: "Когда",
    actions: "Действия",
  },
  kinds: {
    migrate_documents: "Переписать документы до версии {version}",
    backfill_lookup: "Заполнить поисковую колонку",
  },
  statuses: {
    pending: "Ожидает",
    running: "Выполняется",
    done: "Выполнена",
    failed: "Сбой",
  },
  lists: {
    customers: "Список клиентов",
    knowledge: "Список знаний",
  },
  holdsBack: "Задерживает: {lists}",
  rows: { one: "{scanned} из примерно {estimate} строки", few: "{scanned} из примерно {estimate} строк", many: "{scanned} из примерно {estimate} строк", other: "{scanned} из примерно {estimate} строки" },
  rowsUnknown: { one: "Просмотрена {scanned} строка", few: "Просмотрено {scanned} строки", many: "Просмотрено {scanned} строк", other: "Просмотрено {scanned} строки" },
  changed: { one: "Изменено: {count}, {batches} пачка", few: "Изменено: {count}, {batches} пачки", many: "Изменено: {count}, {batches} пачек", other: "Изменено: {count}, {batches} пачки" },
  failedRows: {
    one: "{count} строку не удалось обновить: {keys}",
    few: "{count} строки не удалось обновить: {keys}",
    many: "{count} строк не удалось обновить: {keys}",
    other: "{count} строки не удалось обновить: {keys}",
  },
  dueSince: "Ожидает с {time}",
  doneAt: "Выполнена {time}",
  lastBatch: "Последняя пачка {time}",
  isStalled: "Застряла",
  retry: "Пройти заново",
  retried: "Задача снова проходит свою таблицу.",
  indexing: {
    title: "Обновляем поиск",
    body: "Некоторые старые записи могут несколько минут не отображаться в этом списке.",
  },
};
