/** `adminSystem.folds.*` texts of the System page's folded rows on a phone, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminSystemFoldsEn } from "./adminSystemFolds.en";

export const adminSystemFoldsEs: Translation<typeof adminSystemFoldsEn> = {
  none: "Ninguno",
  live: { one: "{count} activo", other: "{count} activos" },
  stale: { one: "{count} inactivo", other: "{count} inactivos" },
  allClosed: "Todos cerrados",
  notClosed: { one: "{count} sin cerrar", other: "{count} sin cerrar" },
  due: { one: "{count} pendiente", other: "{count} pendientes" },
  deadJobs: { one: "{count} tarea", other: "{count} tareas" },
  noneInError: "Ninguno con error",
  inError: { one: "{count} con error", other: "{count} con error" },
  expiring: { one: "{count} token por vencer", other: "{count} tokens por vencer" },
  allMatch: "Todo coincide",
  noneOpen: "Ninguno abierto",
  open: { one: "{count} abierto", other: "{count} abiertos" },
};
