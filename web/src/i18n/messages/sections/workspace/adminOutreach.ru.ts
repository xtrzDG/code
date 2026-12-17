/** `adminOutreach.*` texts of the platform admin's Outreach page, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminOutreachEn } from "./adminOutreach.en";

export const adminOutreachRu: Translation<typeof adminOutreachEn> = {
  nav: "Рассылки",
  title: "Рассылки и визиты",
  description:
    "Кто открывает сайт по вашим ссылкам (?ref= и utm_*), кто регистрируется и кто платит: последние 30 дней, время в UTC. Подсчёт без cookies; адреса не сохраняются.",
  stripe: {
    live: "Stripe принимает реальные платежи (live-режим).",
    test: "Stripe в тестовом режиме: реальные деньги не списываются.",
    not_configured: "Stripe не настроен.",
  },
  referrals: {
    title: "Визиты по коду ссылки",
    description: "Визиты публичного сайта по ссылкам с кодом ref или кампанией, сначала самые посещаемые.",
    empty: "За последние 30 дней визитов по ссылкам кампаний не было.",
    code: "Код ref",
    noCode: "только utm",
    last7: "7 дней",
    last30: "30 дней",
    lastVisit: "Последний визит",
    countries: "Страны",
  },
  visits: {
    title: "Последние визиты",
    description: "50 последних визитов по ссылкам кампаний.",
    empty: "Визитов пока нет.",
    time: "Время",
    page: "Страница",
    code: "Код ref",
    campaign: "Источник / канал / кампания",
    from: "Откуда пришёл",
    country: "Страна",
    browser: "Браузер",
  },
  signups: {
    title: "Новые владельцы",
    description: "Аккаунты, созданные за последние 30 дней, сначала новые, со ссылкой, по которой пришли.",
    empty: "За последние 30 дней новых владельцев нет.",
    date: "Регистрация",
    contact: "E-mail или телефон",
    businesses: "Бизнесы",
    noBusiness: "пока нет",
    code: "Код ref",
    campaign: "Источник / кампания",
  },
  payments: {
    title: "Оплаты",
    description: "Счета, оплаченные за последние 30 дней, сначала новые.",
    empty: "За последние 30 дней оплат не было.",
    date: "Оплачен",
    business: "Бизнес",
    amount: "Сумма",
    status: "Статус",
    mode: "Режим",
    modes: {
      live: "боевой",
      test: "тест",
      unknown: "—",
    },
    statuses: {
      issued: "выставлен",
      paid: "оплачен",
      failed: "не прошёл",
      void: "аннулирован",
    },
  },
};
