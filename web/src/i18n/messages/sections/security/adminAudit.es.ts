/** `adminAudit.*` texts of /admin/audit, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminAuditEn } from "./adminAudit.en";

export const adminAuditEs: Translation<typeof adminAuditEn> = {
  nav: "Auditoría",
  title: "Auditoría",
  description: "La verificación diaria contra manipulaciones de cada registro de auditoría, y el registro propio de la plataforma: inicios de sesión fallidos, bloqueos, cierres de sesión y rotaciones de claves.",
  chains: {
    title: "Verificación contra manipulaciones",
    platform: "Registro de la plataforma",
    intact: "Registros sin cambios",
    broken: "Registros modificados",
    allIntact: "Las últimas verificaciones encontraron el registro de cada negocio tal como se escribió.",
    brokenList: "Registros con cambios detectados",
    business: "Negocio",
    entry: "Entrada",
    problem: "Problema",
    checked: "Verificado",
    platformName: "Plataforma",
  },
  log: {
    title: "Registro de la plataforma",
    description: "Entradas que no mencionan ningún negocio, de la más reciente a la más antigua. La dirección de un código de acceso solo aparece como una huella cifrada con clave, nunca como la dirección.",
    filters: "Filtrar el registro de la plataforma",
    event: "Evento",
    allEvents: "Todos los eventos",
    when: "Cuándo",
    what: "Qué",
    who: "Quién",
    address: "Dirección de red",
    entry: "Entrada",
    empty: "Todavía no hay entradas",
    emptyFiltered: "No hay entradas para este evento",
    unknownPerson: "Persona desconocida",
    system: "Sistema",
    restricted: "El registro de la plataforma muestra los inicios de sesión de todas las personas con sus direcciones de red, así que solo lo ven los administradores autorizados a leer el registro de seguridad.",
  },
  events: {
    login_failed: "Código incorrecto",
    otp_locked: "Código bloqueado",
    mfa_locked: "Segundo paso bloqueado",
    logout: "Cierre de sesión",
    key_rotation: "Rotación de clave",
  },
};
