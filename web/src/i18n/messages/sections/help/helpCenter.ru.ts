/** `helpCenter.*` texts of the help center and the support panel, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { helpCenterEn } from "./helpCenter.en";

export const helpCenterRu: Translation<typeof helpCenterEn> = {
  title: "Помощь",
  description: "Короткие инструкции по каждому разделу кабинета.",
  searchFieldLabel: "Поиск по справке",
  searchPlaceholder: "Telegram, запись, счёт…",
  search: "Найти",
  clearSearch: "Очистить поиск",
  results: {
    one: "Найдена {count} статья",
    few: "Найдено {count} статьи",
    many: "Найдено {count} статей",
    other: "Найдено {count} статьи",
  },
  noResults: "По запросу «{query}» ничего не найдено. Попробуйте другое слово.",
  topics: {
    getting_started: "Первые шаги",
    channels: "Каналы",
    daily_work: "Ежедневная работа",
    account: "Аккаунт и оплата",
  },
  allArticles: "Все статьи",
  related: "Читайте также",
  otherLanguage: "Эта статья ещё не переведена, поэтому показана на языке: {language}.",
  pageHelp: "Справка по этой странице",
  drawerTitle: "Помощь",
  openInCenter: "Открыть в справочном центре",
  back: "Назад",
  stillStuck: "Не получилось?",
  stillStuckLead: "Напишите нам — ответит человек из команды.",
  noSupportLead: "Проверьте статус платформы: если что-то не работает у всех, команда уже этим занимается.",
  tipsAgain: "Снова показать подсказки",
  tipsShown: "Подсказки снова появятся на страницах «Входящие», «Помощник» и «Каналы».",
  opensInNewTab: "откроется в новой вкладке",
  support: {
    title: "Помощь и поддержка",
    center: "Справочный центр",
    whatsNew: "Что нового",
    unread: {
      one: "{count} новое",
      few: "{count} новых",
      many: "{count} новых",
      other: "{count} нового",
    },
    status: "Статус платформы",
    contact: "Написать в поддержку",
    whatsapp: "WhatsApp",
    telegram: "Telegram",
    email: "Эл. почта",
  },
};
