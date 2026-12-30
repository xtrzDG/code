/** `loginOptions.*` texts of the sign-in code channels, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { loginOptionsEn } from "./loginOptions.en";

export const loginOptionsEs: Translation<typeof loginOptionsEn> = {
  channelLabel: "Enviar el código por",
  noEmail: "Ahora no se pueden enviar códigos de acceso por correo.",
  noPhoneChannels: "Ahora no se pueden enviar códigos de acceso a números de teléfono de este país.",
  useEmail: "Iniciar sesión con correo",
  usePhone: "Iniciar sesión con un número de teléfono",
  nothingAvailable: "El inicio de sesión no está disponible temporalmente. Vuelve a intentarlo más tarde.",
  restricted: "El registro no está disponible en este país.",
};
