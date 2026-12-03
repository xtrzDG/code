/** `adminAudit.*` texts of /admin/audit, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminAuditEn } from "./adminAudit.en";

export const adminAuditRu: Translation<typeof adminAuditEn> = {
  nav: "Аудит",
  title: "Аудит",
  description: "Ежедневная проверка всех журналов действий на подделку и собственный журнал платформы: неудачные входы, блокировки, выходы и смена ключей.",
  chains: {
    title: "Проверка на подделку",
    platform: "Журнал платформы",
    intact: "Неизменённые журналы",
    broken: "Изменённые журналы",
    allIntact: "Последние проверки нашли журнал каждого заведения в том виде, в каком он был записан.",
    brokenList: "Журналы, в которых найдены изменения",
    business: "Заведение",
    entry: "Запись журнала",
    problem: "Проблема",
    checked: "Проверено",
    platformName: "Платформа",
  },
  log: {
    title: "Журнал платформы",
    description: "Записи, не связанные с конкретным заведением, сначала новые. Адрес, на который ушёл код входа, виден только как хеш с ключом, но никогда сам адрес.",
    filters: "Фильтр журнала платформы",
    event: "Событие",
    allEvents: "Все события",
    when: "Когда",
    what: "Что",
    who: "Кто",
    address: "Сетевой адрес",
    entry: "Запись журнала",
    empty: "Записей пока нет",
    emptyFiltered: "Для этого события записей нет",
    unknownPerson: "Неизвестный человек",
    system: "Система",
    restricted: "Журнал платформы показывает входы всех людей с их сетевыми адресами, поэтому его видят только администраторы с правом читать журнал безопасности.",
  },
  events: {
    login_failed: "Неверный код",
    otp_locked: "Код заблокирован",
    mfa_locked: "Второй шаг заблокирован",
    logout: "Выход",
    key_rotation: "Смена ключа",
  },
};
