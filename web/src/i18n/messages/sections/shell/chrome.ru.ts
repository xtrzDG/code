/** `chrome.*` texts of the page's compact chrome on a phone, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { chromeEn } from "./chrome.en";

export const chromeRu: Translation<typeof chromeEn> = {
  pageInfo: "Об этой странице",
  liveDot: "{status}. {updated}",
  filters: {
    open: "Фильтры",
    openWithCount: "Фильтры ({count})",
    title: "Фильтры",
    clear: "Сбросить фильтры",
    show: "Показать",
  },
};
