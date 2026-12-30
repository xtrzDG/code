/** `billingLifecycle.*` texts of Settings → Billing (why owners cancel, the offers instead, the seasonal pause), in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { billingLifecycleEn } from "./billingLifecycle.en";

export const billingLifecycleRu: Translation<typeof billingLifecycleEn> = {
  reasons: {
    too_expensive: "Слишком дорого",
    seasonal_break: "Мы закрываемся на сезон",
    not_enough_use: "Сейчас нам пишут и звонят слишком мало клиентов",
    missing_feature: "Не умеет того, что нам нужно",
    answer_quality: "Ответы недостаточно хорошие",
    switched_provider: "Переходим на другой сервис",
    closing_business: "Закрываем бизнес",
    somethingElse: "Другое",
  },
  cancel: {
    reasonLegend: "Какая главная причина?",
    reasonHint: "Это помогает нам становиться лучше, и, возможно, найдётся вариант, который подойдёт вам больше, чем отмена.",
    detailsLabel: "Хотите что-то добавить?",
    detailsPlaceholder: "Своими словами",
    continue: "Продолжить",
    offerTitle: "Прежде чем вы уйдёте",
    cancelAnyway: "Нет, всё равно отменить",
    back: "Назад",
  },
  offerKinds: {
    pause: "Сезонная пауза",
    downgrade: "Тариф дешевле",
    credit: "Разовый бонус на оплату",
  },
  offers: {
    pause: {
      title: "Возьмите сезонную паузу вместо отмены",
      description:
        "Месяц паузы стоит {price}: помощник продолжает принимать заявки, каналы остаются подключёнными, а полный сервис вернётся сам.",
      confirm: {
        one: "Пауза на {count} месяц",
        few: "Пауза на {count} месяца",
        many: "Пауза на {count} месяцев",
        other: "Пауза на {count} месяца",
      },
    },
    downgrade: {
      title: "Оставьте помощника, но платите меньше",
      description:
        "«{plan}» стоит {price}. Ваши ответы, каналы и настройки останутся как есть; новая цена действует со следующего счёта.",
      confirm: "Перейти на «{plan}»",
    },
    credit: {
      title: "Оставайтесь — {amount} за наш счёт",
      description: "Мы зачислим {amount} на ваш аккаунт; сумма вычтется из следующего счёта.",
      confirm: "Получить бонус",
    },
    taken: {
      pause: "Пауза запланирована",
      downgrade: "Тариф изменён",
      credit: "Бонус зачислен на ваш аккаунт",
    },
  },
  pause: {
    title: "Сезонная пауза",
    description:
      "Закрываетесь на сезон? Поставьте паузу вместо отмены: помощник продолжает принимать заявки, каналы остаются подключёнными, а полный сервис вернётся сам.",
    price: "{price} в месяц — {percent}% от вашего тарифа",
    monthsLegend: "На сколько",
    months: { one: "{count} месяц", few: "{count} месяца", many: "{count} месяцев", other: "{count} месяца" },
    window: "С {start} по {until}",
    submit: "Пауза с {date}",
    allowance: "Месяцев на паузе: {months} {window}.",
    allowanceMonths: { one: "{used} из {cap}", few: "{used} из {cap}", many: "{used} из {cap}", other: "{used} из {cap}" },
    allowanceWindow: {
      one: "за последний {window} месяц",
      few: "за последние {window} месяца",
      many: "за последние {window} месяцев",
      other: "за последние {window} месяца",
    },
    scheduledTitle: "Пауза запланирована",
    scheduled:
      "С {start} по {until} помощник только принимает заявки. Автоплатежи выключены; платежи по полной цене возобновятся после паузы.",
    callOff: "Отменить паузу",
    calledOff: "Пауза отменена",
    pausedTitle: "На паузе до {date}",
    paused:
      "Помощник только принимает заявки; каналы остаются подключёнными. Каждый месяц паузы оплачивается в размере {percent}% от вашего тарифа.",
    resume: "Вернуть полный сервис",
    resumeTitle: "Вернуть полный сервис сейчас?",
    resumeDescription:
      "Помощник снова будет отвечать клиентам и принимать записи. Если этот месяц паузы уже оплачен, полный сервис вернётся по его окончании; если нет — сразу, и нужно будет оплатить следующий период.",
    resumed: "Полный сервис возвращается",
    plansHint: "Во время паузы тариф не меняется; чтобы сменить его, верните полный сервис.",
    unavailable: {
      not_active: "Пауза доступна для оплаченной помесячной подписки.",
      not_monthly: "Годовой тариф нельзя поставить на паузу.",
      allowance_used: "За последние двенадцать месяцев уже использовано четыре месяца паузы; поставить её снова можно будет позже.",
    },
  },
  facts: {
    pause: "Сезонная пауза",
  },
  errors: {
    offerGone: "Это предложение больше недоступно. Закройте окно и попробуйте снова.",
    pauseGone: "Сейчас пауза невозможна. Обновите страницу, чтобы узнать почему.",
  },
};
