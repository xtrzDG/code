/** `digestChannels.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { digestChannelsEn } from "./digestChannels.en";

export const digestChannelsRu: Translation<typeof digestChannelsEn> = {
  title: "Куда приходят",
  email: "Эл. почта",
  emailTo: "На {email}",
  emailMissing: "Вы входите по телефону, поэтому адреса эл. почты для отправки нет.",
  emailNotReady: "Эл. почта сейчас недоступна.",
  push: "Устройства",
  devices: {
    one: "Уведомления включены на {count} устройстве",
    few: "Уведомления включены на {count} устройствах",
    many: "Уведомления включены на {count} устройствах",
    other: "Уведомления включены на {count} устройства",
  },
  noDevices: "Уведомления пока не включены ни на одном устройстве.",
  manageDevices: "Настройки уведомлений",
  telegram: "Telegram",
  telegramHint: "Полный отчёт от Telegram-аккаунта платформы.",
  telegramChat: "Чат в Telegram",
  telegramNoChats: "Сначала привяжите чат в Telegram: «Каналы → Уведомления сотрудникам в Telegram».",
  openChannels: "Открыть «Каналы»",
  telegramNotReady: "Telegram сейчас недоступен.",
  whatsapp: "WhatsApp",
  whatsappHint: "Краткая сводка со ссылкой с номера платформы.",
  whatsappNumber: "Ваш номер WhatsApp",
  whatsappNumberHint: "С кодом страны. Выбирая WhatsApp, вы соглашаетесь получать эти сообщения.",
  whatsappNotReady: "Сводки в WhatsApp сейчас недоступны.",
  save: "Сохранить",
  invalidNumber: "Введите полный номер, начиная с плюса и международного кода страны.",
  refusals: {
    telegramNotAvailable: "Сводки в Telegram сейчас недоступны.",
    telegramChatNotLinked: "Этот чат больше не привязан к бизнесу. Выберите другой или привяжите его снова.",
    whatsappNotAvailable: "Сводки в WhatsApp сейчас недоступны.",
    whatsappNumberMissing: "Введите номер WhatsApp, на который будут приходить сводки.",
  },
};
