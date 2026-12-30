/** `devices.*` texts of Account → Security, signed-in devices, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { devicesEn } from "./devices.en";

export const devicesRu: Translation<typeof devicesEn> = {
  title: "Где выполнен вход",
  description:
    "Все браузеры и телефоны, где выполнен вход в ваш аккаунт. Сеанс, которым никто не пользуется 7 дней, завершается сам.",
  descriptionAdmin:
    "Все браузеры и телефоны, где выполнен вход в ваш аккаунт. У администратора платформы сеанс завершается после 12 часов бездействия и через сутки после входа.",
  thisDevice: "Это устройство",
  kind: {
    desktop: "Компьютер",
    phone: "Телефон",
    tablet: "Планшет",
    unknown: "Устройство",
  },
  on: "{browser} на {system}",
  signedIn: "Вход: {date}",
  lastUsed: "Последнее использование: {date}",
  from: "с адреса {address}",
  fromCountry: "с адреса {address} ({country})",
  twoFactor: "Со вторым фактором",
  oneFactor: "С кодом входа",
  ends: "Завершится сам: {date}",
  end: "Выйти",
  endLabel: "Выйти на устройстве {device}",
  endTitle: "Выйти на этом устройстве?",
  endDescription: "Тому, кто им пользуется, придётся войти заново.",
  ended: "Выход на устройстве выполнен",
  endOthers: "Выйти на других устройствах",
  endOthersTitle: "Выйти на всех других устройствах?",
  endOthersDescription:
    "Всем браузерам и телефонам, кроме этого, придётся войти заново.",
  endedOthers: {
    one: "Выход выполнен на {count} устройстве",
    few: "Выход выполнен на {count} устройствах",
    many: "Выход выполнен на {count} устройствах",
    other: "Выход выполнен на {count} устройства",
  },
  endAll: "Выйти везде",
  endAllTitle: "Выйти на всех устройствах, включая это?",
  endAllDescription:
    "Всем браузерам и телефонам, включая этот, придётся войти заново. Используйте это, если думаете, что в вашем аккаунте кто-то чужой.",
  onlyThis: "Вход выполнен только на этом устройстве.",
  notYou:
    "Не узнаёте устройство? Выйдите на нём, а затем включите приложение-аутентификатор выше.",
};
