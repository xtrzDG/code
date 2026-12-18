/** `workspaceCommon.*` texts shared by channels, billing, settings and the admin, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { workspaceCommonEn } from "./common.en";

export const workspaceCommonEs: Translation<typeof workspaceCommonEn> = {
  copy: "Copiar",
  copied: "Copiado",
  copyFailed: "No se pudo copiar. Selecciona el texto y cópialo a mano.",
  ownerOnlyChange: "Solo el dueño puede cambiar esto. Puedes echar un vistazo.",
  ownerOnlyTitle: "Solo para el dueño",
  ownerOnlyDescription: "Solo el dueño del negocio puede ver esta parte.",
  loadMore: "Mostrar más",
  usage: {
    notIncluded: "No incluido",
  },
  plans: {
    chat: "Plan Small",
    voice_and_chat: "Plan Medium",
    plus: "Plan Large",
  },
};
