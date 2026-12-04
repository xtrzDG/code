/** `formFields.*` texts of the UI kit's date and time fields and of self-saving settings forms, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { formFieldsEn } from "./formFields.en";

export const formFieldsFr: Translation<typeof formFieldsEn> = {
  time: {
    hours: "Heures",
    minutes: "Minutes",
    dayPeriod: "AM ou PM",
    empty: "Non défini",
  },
  date: {
    placeholder: "Choisir une date",
    open: "Ouvrir le calendrier",
    calendar: "Calendrier",
    previousMonth: "Mois précédent",
    nextMonth: "Mois suivant",
    today: "Aujourd’hui",
    clear: "Effacer",
    date: "Jour",
    time: "Heure",
  },
  autosave: {
    hint: "Les modifications s’enregistrent automatiquement.",
    saving: "Enregistrement…",
    saved: "Enregistré",
    failed: "Non enregistré",
    retry: "Réessayer",
  },
};
