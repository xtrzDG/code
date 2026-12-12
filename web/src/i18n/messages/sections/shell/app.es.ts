/** `app.*` texts of the installed app and the offline page, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { appEn } from "./app.en";

export const appEs: Translation<typeof appEn> = {
  shortName: "Asistentes",
  offlineTitle: "Estás sin conexión",
  offlineDescription: "El panel necesita internet. Se vuelve a abrir en cuanto recuperes la conexión.",
  offlineRetry: "Reintentar",
};
