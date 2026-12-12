/** `account.*` texts of the user menu, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { accountEn } from "./account.en";

export const accountEs: Translation<typeof accountEn> = {
  menu: "Cuenta y preferencias",
  signedInAs: "Sesión iniciada como",
  preferences: "Preferencias",
  businesses: "Todos los negocios",
  admin: "Administración de la plataforma",
  install: "Instalar la app",
  installHint: "Abre el panel desde tu pantalla de inicio o tu Dock, como una app.",
  installIosTitle: "Instala la app en iPhone o iPad",
  installIosSteps: "En Safari, toca Compartir en la parte inferior de la pantalla y luego “Agregar a inicio”.",
  motion: "Reducir el movimiento",
  motionHint: "Mantiene el panel quieto en este dispositivo: sin animaciones, números que cuentan ni efectos 3D. La configuración de tu dispositivo siempre se respeta.",
};
