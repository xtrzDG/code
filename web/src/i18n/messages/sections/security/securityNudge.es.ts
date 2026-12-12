/** `securityNudge.*` texts of the owner's second-factor banner, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { securityNudgeEn } from "./securityNudge.en";

export const securityNudgeEs: Translation<typeof securityNudgeEn> = {
  title: "Protege los datos de tus clientes: activa un segundo factor",
  description:
    "Con una llave de acceso o una app de autenticación, un código de acceso robado no basta para abrir tu panel.",
  teamGrew:
    "Tu equipo creció: más personas pueden ver los datos de tus clientes. Activa un segundo factor.",
  action: "Activar",
  dismiss: "Ahora no",
};
