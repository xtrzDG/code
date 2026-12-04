/** `chrome.*` texts of the page's compact chrome on a phone, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { chromeEn } from "./chrome.en";

export const chromeEs: Translation<typeof chromeEn> = {
  pageInfo: "Sobre esta página",
  liveDot: "{status}. {updated}",
  filters: {
    open: "Filtros",
    openWithCount: "Filtros: {count} aplicados",
    title: "Filtros",
    clear: "Quitar filtros",
    show: "Mostrar",
  },
};
