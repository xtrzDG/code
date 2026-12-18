/** `assistantChat.*` in Russian: the test chat (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantChatEn } from "./assistantChat.en";

export const assistantChatRu: Translation<typeof assistantChatEn> = {
  chat: {
    newConversation: "Новый разговор",
    logLabel: "Тестовый разговор",
    emptyTitle: "Начните тестовый разговор",
    emptyDescription: "Спросите то, что спрашивают ваши клиенты, на любом языке. Или попробуйте один из вопросов:",
    suggestions: {
      hours: "Какие у вас часы работы?",
      price: "Сколько это стоит?",
      booking: "Хочу записаться на завтра в 19:00 на 4 человек",
      human: "Можно поговорить с человеком?",
    },
    typing: "Помощник пишет…",
    choicesLabel: "Варианты ответа",
    inputLabel: "Сообщение",
    placeholder: "Напишите сообщение…",
    inputHint: {
      one: "Enter — отправить, Shift+Enter — новая строка. До {count} символа.",
      few: "Enter — отправить, Shift+Enter — новая строка. До {count} символов.",
      many: "Enter — отправить, Shift+Enter — новая строка. До {count} символов.",
      other: "Enter — отправить, Shift+Enter — новая строка. До {count} символа.",
    },
    send: "Отправить",
    failed: "Не отправлено.",
    silent: "Помощник молчит: разговор передан человеку.",
    handedOffTitle: "Передано человеку",
    handedOffDescription: "В настоящем чате сейчас ответили бы ваши сотрудники, поэтому помощник молчит. Начните новый разговор, чтобы продолжить проверку.",
    guardRewritten: "Цифры проверены и исправлены",
    guardHandedOff: "Передано человеку: сомнение в цифре",
    handedOff: "Передано человеку",
    bookingsCreated: {
      one: "Создана {count} тестовая запись",
      few: "Создано {count} тестовые записи",
      many: "Создано {count} тестовых записей",
      other: "Создано {count} тестовой записи",
    },
    leadsCreated: {
      one: "Создана {count} тестовая заявка",
      few: "Создано {count} тестовые заявки",
      many: "Создано {count} тестовых заявок",
      other: "Создано {count} тестовой заявки",
    },
    toolCalls: {
      one: "{count} вызов инструмента",
      few: "{count} вызова инструментов",
      many: "{count} вызовов инструментов",
      other: "{count} вызова инструментов",
    },
    toolError: "Ошибка",
    toolInput: "Вход",
    toolResult: "Результат",
    noVersionsTitle: "Пока нечего проверять",
    noVersionsDescription: "Примените изменения, чтобы подготовить первое обновление помощника, а затем поговорите с ним здесь.",
    errors: {
      service: "Языковая модель сейчас недоступна. Попробуйте через минуту.",
    },
  },
};
