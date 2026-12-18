/** `formFields.*` texts of the UI kit's date and time fields and of self-saving settings forms, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { formFieldsEn } from "./formFields.en";

export const formFieldsEs: Translation<typeof formFieldsEn> = {
  time: {
    hours: "Horas",
    minutes: "Minutos",
    dayPeriod: "a. m. o p. m.",
    empty: "Sin definir",
  },
  date: {
    placeholder: "Elige una fecha",
    open: "Abrir el calendario",
    calendar: "Calendario",
    previousMonth: "Mes anterior",
    nextMonth: "Mes siguiente",
    today: "Hoy",
    clear: "Borrar",
    date: "Fecha",
    time: "Hora",
  },
  autosave: {
    hint: "Los cambios se guardan solos.",
    saving: "Guardando…",
    saved: "Guardado",
    failed: "No se guardó",
    retry: "Reintentar",
  },
};
