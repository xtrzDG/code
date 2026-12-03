/** `legalConsent.*` texts of the sign-in consent line and legal documents dialog, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { legalConsentEn } from "./legalConsent.en";

export const legalConsentRu: Translation<typeof legalConsentEn> = {
  line: "Продолжая, вы принимаете {terms} и подтверждаете, что прочитали документ «{privacy}».",
  terms: "Условия обслуживания",
  privacy: "Политика конфиденциальности",
  cookies: "Заявление о файлах cookie",
  documentUpcoming: "С {date} действует новая версия.",
  otherLanguage: "Этот текст ещё не переведён на ваш язык; он показан на языке: {language}.",
  loading: "Загружаем текст…",
};
