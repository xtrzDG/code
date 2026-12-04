/** `reports.*` in Russian: Overview → Reports (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { reportsEn } from "./reports.en";

export const reportsRu: Translation<typeof reportsEn> = {
  description: "Что помощник сделал за каждый месяц и неделю, и сводки, которые вы об этом получаете.",
  loading: "Загружаем отчёты…",
  opened: "Из вашей сводки",
  past: "Прошлые отчёты",
  kindLabel: "Вид отчёта",
  kinds: {
    monthly: "За месяц",
    weekly: "За неделю",
    daily: "За день",
  },
  empty: {
    title: "Отчётов пока нет",
    monthly: "Первый месячный отчёт формируется 1-го числа — за предыдущий месяц.",
    weekly: "Недельные сводки формируются по понедельникам — за предыдущую неделю.",
    daily: "Ежедневные сводки формируются каждое утро для владельцев, которые их включили.",
  },
  monthSoFar: {
    title: "Этот месяц на сегодня",
    next: "Полный отчёт придёт {date}",
  },
  summary: {
    bookings: { one: "{count} запись", few: "{count} записи", many: "{count} записей", other: "{count} записи" },
    requests: { one: "{count} заявка", few: "{count} заявки", many: "{count} заявок", other: "{count} заявки" },
  },
  delivery: {
    sent: {
      one: "Отправлено {count} владельцу",
      few: "Отправлено {count} владельцам",
      many: "Отправлено {count} владельцам",
      other: "Отправлено {count} владельца",
    },
    quiet: "Не отправлено: период без активности",
    noRecipients: "Ни у кого не было включено",
  },
  details: {
    toggle: "Все цифры",
    caption: "Цифры отчёта в сравнении с предыдущим периодом",
    measure: "Что",
    change: "Изменение",
    before: "было: {value}",
    noCheck: "Средний чек не был задан, поэтому в отчёте нет денежной оценки.",
    ownerCheck: "Сумма оценена по вашему среднему чеку {money}.",
    typicalCheck: "Сумма оценена по типичному для вашего вида бизнеса среднему чеку {money}.",
    bookedPrices: "Сумма рассчитана по ценам того, на что записались.",
    mixedCheck: "Сумма рассчитана по ценам того, на что записались; записи без цены — по среднему чеку {money}.",
  },
  rows: {
    assistantBookings: "Записи от помощника",
    estimate: "Сумма (оценка)",
    staffTime: "Сэкономлено времени сотрудников",
    afterHours: "Разговоры в нерабочее время",
    conversations: "Разговоры",
    customerMessages: "Сообщения клиентов",
    assistantReplies: "Ответы помощника",
    calls: "Принятые звонки",
    bookings: "Все записи",
    requests: "Заявки",
    handoffs: "Понадобился человек",
  },
  duration: {
    hoursMinutes: "{hours} ч {minutes} мин",
    minutes: "{minutes} мин",
  },
  digests: {
    title: "Ваши сводки",
    description: "Что сделал помощник — приходит вам на вашем языке со ссылкой обратно сюда.",
    monthly: "Отчёт за месяц",
    monthlyHint: "1-го числа в 9:00, за предыдущий месяц",
    weekly: "Сводка за неделю",
    weeklyHint: "По понедельникам в 9:00, за предыдущую неделю",
    daily: "Сводка за день",
    dailyHint: "Каждое утро в 9:00, за предыдущий день",
  },
};
