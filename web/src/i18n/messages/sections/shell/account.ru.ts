/** `account.*` texts of the user menu, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { accountEn } from "./account.en";

export const accountRu: Translation<typeof accountEn> = {
  menu: "Аккаунт и настройки",
  signedInAs: "Вы вошли как",
  preferences: "Предпочтения",
  businesses: "Все заведения",
  admin: "Администрирование платформы",
  install: "Установить приложение",
  installHint: "Открывайте кабинет с главного экрана или из Dock, как приложение.",
  installIosTitle: "Установить приложение на iPhone или iPad",
  installIosSteps: "В Safari нажмите «Поделиться» внизу экрана, затем «На экран „Домой“».",
  motion: "Уменьшить движение",
  motionHint: "Кабинет на этом устройстве будет статичным: без анимаций, бегущих цифр и 3D. Настройка самого устройства соблюдается всегда.",
};
