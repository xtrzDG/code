/** `widgetSites.*` texts of Channels → Website chat → the websites allowed to show the chat, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { widgetSitesEn } from "./widgetSites.en";

export const widgetSitesRu: Translation<typeof widgetSitesEn> = {
  title: "Сайты, где может работать чат",
  description:
    "Код чата работает на любом сайте, куда его вставили. Укажите свои сайты, и чат будет работать только на них — тогда никто не сможет пользоваться вашим помощником и вашим тарифом через копию кода.",
  anySite: "Любой сайт",
  sites: { one: "{count} сайт", few: "{count} сайта", many: "{count} сайтов", other: "{count} сайта" },
  listLabel: "Разрешённые сайты",
  empty: "Списка пока нет: чат работает на любом сайте.",
  addFieldLabel: "Адрес сайта",
  addHint: "Как в адресной строке браузера. Адрес с www., а также http и https считаются одним и тем же сайтом.",
  placeholder: "https://trattoria-milano.it",
  add: "Добавить",
  remove: "Удалить {site}",
  invalid: "Это не адрес сайта. Введите его как в адресной строке браузера, например trattoria-milano.it.",
  duplicate: "Этот сайт уже в списке.",
  full: {
    one: "В списке может быть не больше {count} сайта.",
    few: "В списке может быть не больше {count} сайтов.",
    many: "В списке может быть не больше {count} сайтов.",
    other: "В списке может быть не больше {count} сайта.",
  },
  alwaysAllowed: "Ваша страница чата и предпросмотр в этом кабинете работают всегда.",
  ownerOnly: "Изменить этот список может только владелец.",
  save: "Сохранить список",
  saving: "Сохраняем…",
  unsaved: "Не сохранено",
  savedToast: "Список сайтов сохранён",
  clearedToast: "Чат снова работает на любом сайте",
};
