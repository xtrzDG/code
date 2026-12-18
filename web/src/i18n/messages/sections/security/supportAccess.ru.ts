/** `supportAccess.*` texts of platform support in a cabinet, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { supportAccessEn } from "./supportAccess.en";

export const supportAccessRu: Translation<typeof supportAccessEn> = {
  label: "Доступ поддержки платформы",
  owner: {
    title: "Поддержка платформы просматривает ваш кабинет",
    who: "{name}: «{reason}»",
    reason: "Причина: «{reason}»",
    until: "до {time}",
    readOnly: "Поддержка может только смотреть; без вас ничего изменить нельзя.",
    end: "Закрыть доступ",
    endTitle: "Закрыть доступ поддержке платформы?",
    endDescription:
      "Поддержка сразу покинет ваш кабинет, и её разрешение вносить изменения тоже закончится.",
    ended: "У поддержки платформы больше нет доступа",
    allow: "Разрешить поддержке вносить изменения",
    allowHint:
      "Например, если вы попросили настроить помощника за вас. Разрешение закончится само.",
    allowedUntil: "Поддержка может вносить изменения до {time}",
    hours: "На сколько",
    hourOptions: {
      one: "{count} час",
      few: "{count} часа",
      many: "{count} часов",
      other: "{count} часа",
    },
    dayOption: "Сутки",
    weekOption: "Неделя",
    allowed: "Поддержка может вносить изменения",
    stopped: "Поддержка снова может только смотреть",
    staff: "Закрыть доступ или разрешить поддержке изменения может только владелец.",
  },
  support: {
    title: "Вы просматриваете {name} как поддержка платформы",
    readOnly: "Только просмотр: изменения отклоняются.",
    canWrite: "Владелец разрешил изменения до {time}",
    until: "Доступ закончится в {time}",
    leave: "Выйти из кабинета",
    left: "Вы вышли из кабинета",
  },
};
