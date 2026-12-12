/** `dpaNotice.*` texts of the new data processing agreement banner, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dpaNoticeEn } from "./dpaNotice.en";

export const dpaNoticeEs: Translation<typeof dpaNoticeEn> = {
  label: "Nuevo acuerdo de tratamiento de datos",
  title: "El acuerdo de tratamiento de datos tiene una nueva versión ({version})",
  due: "Sustituye a la versión que aceptaste. Léela y acéptala antes del {date}: para aplicar cambios al asistente se necesita la versión vigente.",
  overdue:
    "Sustituye a la versión que aceptaste y debía aceptarse antes del {date}: para aplicar cambios al asistente se necesita la versión vigente, así que léela y acéptala ahora.",
  action: "Leer y aceptar",
};
