/** `changelog.*` texts of "What's new", in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { changelogEn } from "./changelog.en";

export const changelogEs: Translation<typeof changelogEn> = {
  title: "Novedades",
  description: "Lo que cambió últimamente en el panel, de lo más reciente a lo más antiguo.",
  newBadge: "Nuevo",
  emptyTitle: "No hay novedades para mostrar",
  emptyDescription: "Aquí verás los cambios del panel, empezando por los más recientes.",
};
