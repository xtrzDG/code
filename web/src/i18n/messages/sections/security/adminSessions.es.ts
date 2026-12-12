/** `adminSessions.*` texts of the admin's client page, team sign-ins, in Spanish. */

import type { Translation } from "../../../translate";
import type { adminSessionsEn } from "./adminSessions.en";

export const adminSessionsEs: Translation<typeof adminSessionsEn> = {
  title: "Sesiones del equipo",
  description:
    "Quién del equipo de este cliente tiene la sesión iniciada y en cuántos dispositivos. Si se pierde un celular o una cuenta puede estar comprometida, cierra todas las sesiones de esa persona: tendrá que volver a iniciar sesión.",
  roles: {
    owner: "Dueño",
    staff: "Personal",
    agency: "Agencia",
  },
  unnamed: "Miembro sin nombre",
  devices: {
    one: "Sesión iniciada en {count} dispositivo",
    other: "Sesión iniciada en {count} dispositivos",
  },
  notSignedIn: "Sin sesión iniciada",
  signedIn: {
    one: "{count} con sesión iniciada",
    other: "{count} con sesión iniciada",
  },
  lastUsed: "Último uso: {date}",
  end: "Cerrar sesiones",
  endLabel: "Cerrar sesiones de {name}",
  endTitle: "¿Cerrar todas las sesiones de {name}?",
  endDescription:
    "Todos los navegadores y celulares de {name} tendrán que volver a iniciar sesión. El registro de auditoría de la plataforma anota que lo hiciste tú.",
  ended: {
    one: "{count} sesión cerrada",
    other: "{count} sesiones cerradas",
  },
};
