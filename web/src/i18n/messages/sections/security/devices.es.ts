/** `devices.*` texts of Account → Security, signed-in devices, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { devicesEn } from "./devices.en";

export const devicesEs: Translation<typeof devicesEn> = {
  title: "Dónde tienes la sesión iniciada",
  description:
    "Todos los navegadores y celulares con sesión iniciada en tu cuenta. Una sesión que nadie usa durante 7 días se cierra sola.",
  descriptionAdmin:
    "Todos los navegadores y celulares con sesión iniciada en tu cuenta. Como administrador de la plataforma, una sesión se cierra tras 12 horas sin uso y un día después de iniciarla.",
  thisDevice: "Este dispositivo",
  kind: {
    desktop: "Computadora",
    phone: "Celular",
    tablet: "Tableta",
    unknown: "Dispositivo",
  },
  on: "{browser} en {system}",
  signedIn: "Sesión iniciada: {date}",
  lastUsed: "Último uso: {date}",
  from: "desde {address}",
  fromCountry: "desde {address} ({country})",
  twoFactor: "Con un segundo factor",
  oneFactor: "Con un código de inicio de sesión",
  ends: "Se cierra sola: {date}",
  end: "Cerrar sesión",
  endLabel: "Cerrar sesión en {device}",
  endTitle: "¿Cerrar sesión en este dispositivo?",
  endDescription: "Quien lo use tendrá que volver a iniciar sesión.",
  ended: "Se cerró la sesión en el dispositivo",
  endOthers: "Cerrar sesión en los demás",
  endOthersTitle: "¿Cerrar sesión en todos los demás dispositivos?",
  endOthersDescription:
    "Todos los navegadores y celulares, excepto este, tendrán que volver a iniciar sesión.",
  endedOthers: {
    one: "Se cerró la sesión en {count} dispositivo",
    other: "Se cerró la sesión en {count} dispositivos",
  },
  endAll: "Cerrar sesión en todas partes",
  endAllTitle: "¿Cerrar sesión en todos los dispositivos, incluido este?",
  endAllDescription:
    "Todos los navegadores y celulares, incluido este, tendrán que volver a iniciar sesión. Úsalo si crees que alguien más entró en tu cuenta.",
  onlyThis: "Solo este dispositivo tiene la sesión iniciada.",
  notYou:
    "¿No reconoces un dispositivo? Cierra su sesión y luego activa la app de autenticación de arriba.",
};
