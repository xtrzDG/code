/** `publicPricing.*` texts of prices on the public site, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { publicPricingEn } from "./publicPricing.en";

export const publicPricingRu: Translation<typeof publicPricingEn> = {
  volume: {
    title: "Нужен другой объём? Собери свой тариф",
    name: "Свой объём",
    daily: "Обычный день × 30 дней",
    exact: "Объём за месяц",
    direct: "Ввести за месяц",
    estimate: "Рассчитать по дням",
    calls: "Звонки в день",
    length: "Минут на звонок",
    chats: "Чаты в день",
    minutes: "Минут в месяц",
    dialogs: "Чатов в месяц",
    amount: "{price} в месяц",
    included: "{minutes} мин · {dialogs} чатов · {rate} за минуту сверх пакета",
    contact: "Связаться с нами",
    required: "Введи целые числа и укажи хотя бы минуту или один чат.",
    large: "Для такого объёма согласуем цену отдельно.",
    current: "Текущий тариф",
    start: "Создать аккаунт",
  },
  converted: "{price} в месяц в вашей валюте",
  billedIn: "Тарифы для этой страны оплачиваются в {currency}.",
  conversionNote: "Суммы со знаком ≈ — только ориентир: они пересчитаны из евро ({source}, на {date}); оплата — в евро.",
  rateSources: {
    nbg: "официальный курс Национального банка Грузии",
    ecb: "справочный курс Европейского центрального банка",
    official: "официальные курсы центральных банков",
    planning: "плановый курс платформы (не банковский)",
  },
  setup: {
    title: "Настройте сами или доверьте это нам",
    subtitle: "Помощник в обоих случаях один и тот же. Вы выбираете при оформлении подписки.",
    selfTitle: "Самостоятельно",
    selfPrice: "Бесплатно",
    selfPoints: {
      guide: "Восемь коротких шагов с готовыми ответами для вашей сферы",
      test: "Тестовый чат и автоматические проверки перед запуском",
      channels: "Вы подключаете каналы с пошаговой помощью",
    },
    doneTitle: "Под ключ",
    donePrice: "{price} единоразово",
    donePoints: {
      knowledge: "Заполним цены, меню и правила по вашему сайту или файлам",
      channels: "Подключим ваши каналы и переадресацию звонков",
      launch: "Проверим помощника вместе с вами и вместе запустим",
    },
  },
  testimonials: {
    title: "Что говорят владельцы",
  },
};
