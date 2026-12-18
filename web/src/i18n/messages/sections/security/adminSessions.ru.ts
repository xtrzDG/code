/** `adminSessions.*` texts of the admin's client page, team sign-ins, in Russian. */

import type { Translation } from "../../../translate";
import type { adminSessionsEn } from "./adminSessions.en";

export const adminSessionsRu: Translation<typeof adminSessionsEn> = {
  title: "Входы команды",
  description:
    "Кто из команды этого клиента вошёл в систему и на скольких устройствах. Если телефон потерян или аккаунт мог быть взломан, завершите все сеансы этого человека: ему придётся войти заново.",
  roles: {
    owner: "Владелец",
    staff: "Сотрудник",
    agency: "Агентство",
  },
  unnamed: "Участник без имени",
  devices: {
    one: "Вход на {count} устройстве",
    few: "Вход на {count} устройствах",
    many: "Вход на {count} устройствах",
    other: "Вход на {count} устройства",
  },
  notSignedIn: "Не вошёл",
  /** The card folded into a row on a phone. */
  signedIn: {
    one: "Вошёл {count}",
    few: "Вошли {count}",
    many: "Вошли {count}",
    other: "Вошли {count}",
  },
  lastUsed: "Последнее использование: {date}",
  end: "Завершить сеансы",
  endLabel: "Завершить сеансы: {name}",
  endTitle: "Завершить все сеансы: {name}?",
  endDescription:
    "Всем браузерам и телефонам пользователя {name} придётся войти заново. Журнал действий платформы зафиксирует, что это сделали вы.",
  ended: {
    one: "Завершён {count} сеанс",
    few: "Завершено {count} сеанса",
    many: "Завершено {count} сеансов",
    other: "Завершено {count} сеанса",
  },
};
