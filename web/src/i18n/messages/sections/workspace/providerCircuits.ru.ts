/** `providerCircuits.*` texts of the admin System page's provider circuits card, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { providerCircuitsEn } from "./providerCircuits.en";

export const providerCircuitsRu: Translation<typeof providerCircuitsEn> = {
  title: "Предохранители провайдеров",
  description:
    "У каждого провайдера, через которого отправляют фоновые обработчики, есть предохранитель. Пять ошибок за минуту размыкают его: сообщения ждут без обращений, а через 30 с проходит одна пробная попытка. Каждый провайдер занимает не больше половины потоков доставки обработчика.",
  none: "Ни один обработчик не сообщил о своих предохранителях",
  noneDescription: "Обработчики сообщают о предохранителях с каждым сигналом активности; обработчик старого релиза не сообщает ничего.",
  circuit: "Предохранитель",
  state: "Состояние",
  workers: "Обработчики не в норме",
  workersOf: "{notClosed} из {total}",
  failures: "Ошибки за последнюю минуту",
  opened: "Разомкнут",
  states: {
    closed: "Замкнут",
    half_open: "Пробная попытка",
    open: "Разомкнут",
  },
  providers: {
    meta: "Meta (WhatsApp, Messenger, Instagram)",
    telegram: "Telegram (аккаунты бизнесов)",
    platform_bot: "Служебный аккаунт платформы",
    twilio_sms: "SMS-сообщения (Twilio)",
    smtp: "Эл. почта (SMTP)",
    flitt: "Платежи (Flitt)",
    stripe: "Платежи (Stripe)",
    elevenlabs: "Голос (ElevenLabs)",
    web_push: "Веб-уведомления",
    google_calendar: "Google Calendar",
    cal_com: "Система записи (Cal.com)",
    twilio_numbers: "Номера телефонов (Twilio)",
  },
};
