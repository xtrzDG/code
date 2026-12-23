/** `inbox.*` in Russian: the team inbox (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { inboxEn } from "./inbox.en";

export const inboxRu: Translation<typeof inboxEn> = {
  title: "Входящие",
  viewsLabel: "Показать разговоры",
  views: {
    needs_person: "Нужен человек",
    requests: "Заявки",
    mine: "Мои",
    unassigned: "Без ответственного",
    all: "Все",
  },
  moreViews: "Ещё",
  moreViewsChosen: "Ещё: {view}",
  viewCount: {
    one: "{count} разговор",
    few: "{count} разговора",
    many: "{count} разговоров",
    other: "{count} разговора",
  },
  empty: {
    needs_person: {
      title: "Никто не ждёт человека",
      description: "Когда помощник передаёт разговор вашей команде, он сразу появляется здесь.",
    },
    requests: {
      title: "Открытых заявок нет",
      description: "Банкеты, групповые визиты и другие заявки, которые принял помощник, ждут здесь, пока ими кто-нибудь не займётся.",
    },
    mine: {
      title: "Вам ничего не назначено",
      description: "Разговоры, которые вы взяли или которые назначили вам, ждут здесь, пока требуется участие команды.",
    },
    unassigned: {
      title: "У каждого разговора есть ответственный",
      description: "Здесь появляются разговоры, которым нужна команда, но за которые никто не отвечает.",
    },
    all: {
      title: "Разговоров пока нет",
      description: "Разговоры появятся здесь, как только клиенты напишут или позвонят помощнику.",
    },
  },
  showAll: "Все разговоры",
  loading: "Загружаем входящие…",
  listLabel: "Разговоры",
  searchLabel: "Поиск по всем разговорам",
  searchPlaceholder: "Поиск: имя, телефон или текст",
  filters: {
    open: "Фильтры",
    openWithCount: "Фильтры ({count})",
    title: "Фильтры",
    description: "Период, статус и тестовые разговоры применяются ко всем разговорам и к поиску.",
    show: "Показать разговоры",
    clear: "Сбросить фильтры",
  },
  clearSearch: "Очистить поиск",
  row: {
    unassigned: "Никто не назначен",
    you: "Вы",
    notes: {
      one: "{count} заметка",
      few: "{count} заметки",
      many: "{count} заметок",
      other: "{count} заметки",
    },
    request: "Заявка: {type}",
  },
  assign: {
    open: "Назначить",
    menuLabel: "Кто отвечает за этот разговор",
    handledBy: "Отвечает: {name}",
    handledByYou: "Отвечаете вы",
    automatically: "Назначено автоматически",
    nobody: "Пока никто не отвечает",
    takeIt: "Взять себе",
    unassign: "Снять назначение",
    you: "Вы",
    teammate: "Участник команды",
    waiting: {
      one: "{count} ждёт",
      few: "{count} ждут",
      many: "{count} ждут",
      other: "{count} ждут",
    },
    loading: "Загружаем команду…",
    assigned: "Теперь за разговор отвечает {name}",
    taken: "Теперь за разговор отвечаете вы",
    cleared: "Теперь никто не назначен",
    conflict: "Кто-то только что изменил ответственного за этот разговор. Вот как обстоят дела сейчас.",
    colleague: "За этот разговор отвечает коллега. Попросите владельца передать его вам.",
    notMember: "Этого человека больше нет в команде.",
  },
};
