/** `setupGuide.*` in Russian: the setup guide card and milestones (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { setupGuideEn } from "./setupGuide.en";

export const setupGuideRu: Translation<typeof setupGuideEn> = {
  titleSetup: "Настройте помощника",
  titleLive: "Приведите первых клиентов",
  descriptionSetup: "Каждый шаг открывается там, где вы остановились. Помощник начнёт отвечать клиентам после публикации.",
  liveSince: "Отвечает клиентам с {date}",
  minutesLeft: {
    one: "осталось около {count} минуты",
    few: "осталось около {count} минут",
    many: "осталось около {count} минут",
    other: "осталось около {count} минуты",
  },
  continueSetup: "Продолжить настройку",
  afterLaunchHint: "После запуска: проверка с вашего телефона, второй канал и ссылка для клиентов.",
  minutes: "{count} мин",
  optional: "необязательно",
  skip: "Пропустить",
  unskip: "Вернуть",
  skipLabel: "Пропустить «{step}»",
  unskipLabel: "Вернуть «{step}»",
  status: {
    next: "Следующий",
    skipped: "Пропущен",
  },
  phone: {
    description: "Наведите камеру телефона на код и напишите помощнику так, как написал бы клиент.",
    qrAlt: "QR-код ссылки {link}",
    copyLink: "Скопировать ссылку",
    unavailable: "Страница чата выключена. Включите чат на сайте в разделе «Каналы» или напишите с телефона в подключённый мессенджер.",
    orTelegram: "Или в Telegram:",
    listening: "Ждём ваше сообщение…",
    hint: "Шаг будет выполнен, когда придёт ваше сообщение.",
    success: "Работает: ваше сообщение дошло до помощника.",
    hide: "Скрыть",
  },
  finished: {
    title: "Всё готово",
    description: "Помощник отвечает клиентам, и они знают, где его найти.",
    dismiss: "Скрыть эту карточку",
  },
  wins: {
    title: "Достижения",
    first_conversation: "Первый разговор с клиентом",
    first_booking: "Первая запись",
    first_after_hours_booking: "Первая запись в нерабочее время",
  },
  ring: {
    title: "Настройка",
    label: "Настройка: {percent}% выполнено",
    short: "{percent}%",
  },
  celebrations: {
    first_conversation: {
      title: "Написал первый клиент",
      description: "Помощник ответил. Разговор — во входящих.",
    },
    first_booking: {
      title: "Первая запись",
      description: "Помощник сам записал клиента.",
    },
    first_after_hours_booking: {
      title: "Запись, пока вы были закрыты",
      description: "Клиент записался в нерабочее время, и никому не пришлось отвечать.",
    },
    openInbox: "Открыть входящие",
    openBookings: "Открыть записи",
    close: "Закрыть",
  },
};
