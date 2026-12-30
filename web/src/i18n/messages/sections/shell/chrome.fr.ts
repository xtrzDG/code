/** `chrome.*` texts of the page's compact chrome on a phone, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { chromeEn } from "./chrome.en";

export const chromeFr: Translation<typeof chromeEn> = {
  pageInfo: "À propos de cette page",
  liveDot: "{status}. {updated}",
  filters: {
    open: "Filtres",
    openWithCount: "Filtres ({count})",
    title: "Filtres",
    clear: "Effacer les filtres",
    show: "Afficher",
  },
};
