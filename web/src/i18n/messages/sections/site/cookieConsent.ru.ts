/** `cookieConsent.*`: the public site's cookie banner, the way to reopen it from the footer and the cookie statement page (/[locale]/cookies), in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { cookieConsentEn } from "./cookieConsent.en";

export const cookieConsentRu: Translation<typeof cookieConsentEn> = {
  title: "Файлы cookie на этом сайте",
  text: "Мы используем файлы cookie, без которых сайт не работает. С вашего согласия мы также запоминаем, какая страница или ссылка впервые привела вас сюда, чтобы знать, откуда к нам приходят новые заведения. Мы не используем рекламные cookie и cookie сторонних сервисов для отслеживания. Изменить выбор можно в любое время через «Настройки cookie» внизу страницы.",
  statementLink: "Прочитать заявление о файлах cookie",
  accept: "Принять",
  reject: "Отклонить",
  close: "Закрыть и продолжить без согласия",
  failed: "Не удалось сохранить ваш выбор. Попробуйте ещё раз.",
  settings: "Настройки cookie",
  nav: "Заявление о файлах cookie",
  description: "Какие файлы cookie используют сайт и кабинет платформы, для чего нужен каждый из них, сколько он хранится и как дать или отозвать согласие.",
};
