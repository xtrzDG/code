/** `quickReplies.*` texts of Settings → Quick replies, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { quickRepliesEn } from "./quickReplies.en";

export const quickRepliesRu: Translation<typeof quickRepliesEn> = {
  description:
    "Ответы, которые ваша команда отправляет часто, готовые на каждом языке вашего заведения. В разговоре наберите /, чтобы вставить ответ: имя клиента и запись подставятся сами.",
  add: "Новый быстрый ответ",
  loading: "Загружаем быстрые ответы…",
  emptyTitle: "Быстрых ответов пока нет",
  emptyDescription: "Часы работы, как добраться, «мы вам перезвоним»: напишите один раз и отправляйте в два касания.",
  listLabel: "Быстрые ответы",
  languages: "Языки",
  variablesUsed: "Подставляет",
  edit: "Изменить",
  editLabel: "Изменить быстрый ответ «{title}»",
  delete: "Удалить",
  deleteLabel: "Удалить быстрый ответ «{title}»",
  confirmDelete: {
    title: "Удалить этот быстрый ответ?",
    description: "«{title}» исчезнет из списка у всей команды.",
    confirm: "Удалить",
  },
  deleted: "Быстрый ответ удалён",
  saved: "Быстрый ответ сохранён",
  editor: {
    newTitle: "Новый быстрый ответ",
    editTitle: "Изменить быстрый ответ",
    description: "Напишите его на каждом языке ваших клиентов. Сотрудники видят текст на языке разговора.",
    title: "Название",
    titleHint: "Что команда видит в списке.",
    shortcut: "Сокращение",
    shortcutHint: "Набирается после / в поле ответа: буквы, цифры, - и _.",
    shortcutInvalid: "Используйте только буквы, цифры, - и _, без пробелов.",
    texts: "Текст",
    textIn: "Текст ({language})",
    textHint: "Оставьте язык пустым, если он не нужен. Нужен хотя бы один текст.",
    needOneText: "Напишите текст хотя бы на одном языке.",
    insert: "Вставить",
    insertLabel: "Вставить {variable} в текст ({language})",
    save: "Сохранить",
    saving: "Сохраняем…",
    cancel: "Отмена",
    length: "{count} / {max}",
  },
  variables: {
    name: "Имя клиента",
    booking_time: "Время записи",
    business_name: "Название заведения",
  },
  errors: {
    shortcut_taken: "Это сокращение уже занято другим быстрым ответом.",
    too_many_quick_replies: "У заведения может быть не больше 100 быстрых ответов. Удалите тот, которым больше не пользуетесь.",
    unknown_variable: "Подставлять можно только {name}, {booking_time} и {business_name}. Проверьте фигурные скобки в тексте.",
    duplicate_language: "Для каждого языка может быть только один текст.",
  },
};
