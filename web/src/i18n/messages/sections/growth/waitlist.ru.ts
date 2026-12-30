/** `waitlist.*` in Russian: Bookings → Waitlist (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { waitlistEn } from "./waitlist.en";

export const waitlistRu: Translation<typeof waitlistEn> = {
  loading: "Загружаем лист ожидания…",
  filters: {
    label: "Какие заявки",
    active: "Ждут",
    booked: "Записаны",
    ended: "Завершены",
  },
  empty: {
    active: "Никто не ждёт",
    activeDescription:
      "Когда день занят, помощник предлагает клиенту встать в лист ожидания. Место, освободившееся после отмены или переноса, предлагается первому, кому оно подходит.",
    booked: "Записей из листа ожидания пока нет",
    bookedDescription: "Здесь появляются клиенты, согласившиеся на освободившееся место, вместе с их записью.",
    ended: "Пока ничего не завершено",
    endedDescription: "Заявка завершается, когда клиент отказывается, не отвечает вовремя или день проходит.",
  },
  customer: "Клиент",
  wants: "Хочет на {date}",
  window: {
    any: "в любое время",
    between: "{from}–{to}",
    from: "с {from}",
    until: "до {to}",
  },
  nights: { one: "{count} ночь", few: "{count} ночи", many: "{count} ночей", other: "{count} ночи" },
  status: {
    waiting: "Ждёт",
    offered: "Место придержано",
    booked: "Записан",
    expired: "Завершено",
  },
  endReasons: {
    declined: "Отказ от места",
    no_answer: "Нет ответа вовремя",
    date_passed: "День прошёл",
    unreachable: "Не удалось связаться",
    removed: "Убран из листа",
  },
  offer: {
    held: "Придержано для клиента: {place}, {time}",
    heldNoPlace: "Придержано для клиента: {time}",
    until: "До {time}",
    minutesLeft: {
      one: "Осталась {count} минута",
      few: "Осталось {count} минуты",
      many: "Осталось {count} минут",
      other: "Осталось {count} минуты",
    },
    answerDue: "Ждём ответа",
  },
  offerCount: {
    one: "Место предлагали {count} раз",
    few: "Место предлагали {count} раза",
    many: "Место предлагали {count} раз",
    other: "Место предлагали {count} раза",
  },
  joined: "В листе с {time}",
  booked: "Записан {time}",
  ended: "Завершено {time}",
  openConversation: "Открыть разговор",
  remove: "Убрать из листа",
  removeTitle: "Убрать {name} из листа ожидания?",
  removeBody: "Клиенту не будут предлагать освободившиеся места. Место, придержанное для него сейчас, перейдёт следующему в очереди.",
  removeConfirm: "Убрать из листа",
  removed: "Убран из листа ожидания",
  timeZone: "Время указано в поясе {timezone}.",
  settings: {
    title: "Настройки листа ожидания",
    description:
      "Отменённая или перенесённая запись освобождает место: его придерживают для первого клиента, которому оно подходит, и предлагают в его канале и на его языке. Ответ «да» оформляет запись.",
    toggle: "Вести лист ожидания",
    off: "Помощник не предлагает лист ожидания. Клиенты, которые уже в нём, остаются там до своего дня.",
    hold: "Сколько держать освободившееся место",
    holdHint: "Если к этому времени ответа нет, место переходит следующему в очереди.",
    holdOption: { one: "{count} минута", few: "{count} минуты", many: "{count} минут", other: "{count} минуты" },
    save: "Сохранить",
    saved: "Настройки листа ожидания сохранены",
    ownersOnly: "Менять эти настройки может только владелец.",
  },
};
