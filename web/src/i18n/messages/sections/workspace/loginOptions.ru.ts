/** `loginOptions.*` texts of the sign-in code channels, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { loginOptionsEn } from "./loginOptions.en";

export const loginOptionsRu: Translation<typeof loginOptionsEn> = {
  channelLabel: "Отправить код через",
  noEmail: "Сейчас коды входа нельзя отправить по e-mail.",
  noPhoneChannels: "Сейчас коды входа нельзя отправить на номера телефонов этой страны.",
  useEmail: "Войти по e-mail",
  usePhone: "Войти по номеру телефона",
  nothingAvailable: "Вход временно недоступен. Попробуйте позже.",
  restricted: "Регистрация в этой стране недоступна.",
};
