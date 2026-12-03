/** `tunnel.*` texts of the setup tunnel's frame, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { tunnelEn } from "./tunnel.en";

export const tunnelRu: Translation<typeof tunnelEn> = {
  pageTitle: "Создать AI-помощника",
  newAssistant: "Новый помощник",
  railLabel: "Шаги настройки",
  steps: {
    business: "Ваш бизнес",
    place: "Где вы находитесь",
    offer: "Что вы предлагаете",
    hours: "Часы и записи",
    people: "Кто помогает",
    channels: "Где пишут клиенты",
    try: "Попробовать",
    launch: "Запуск",
  },
  stepOf: "Шаг {number} из {total}",
  stepState: {
    done: "готово",
    skipped: "пропущено",
    current: "вы здесь",
    todo: "впереди",
  },
  announce: "Шаг {number} из {total}: {title}",
  announceFinale: "Ваш помощник запущен",
  back: "Назад",
  continue: "Продолжить",
  skip: "Пропустить пока",
  enterHint: "или нажмите Enter",
  exit: "Сохранить и выйти",
  saving: "Сохраняем…",
  saved: "Сохранено",
  saveFailed: "Ещё не сохранено",
  ownerOnlyTitle: "Владелец создаёт помощника",
  ownerOnlyText: "Настроить его может только владелец заведения «{business}». Разговоры, записи и заявки появятся в кабинете, когда помощник заработает.",
  openCabinet: "Открыть кабинет",
};
