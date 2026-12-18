/** `adminTeam.*` texts of the platform admin team page, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminTeamEn } from "./adminTeam.en";

export const adminTeamEs: Translation<typeof adminTeamEn> = {
  nav: "Equipo",
  title: "Equipo de administración",
  description:
    "Quién puede abrir las páginas de administración y qué puede hacer cada rol. Cada cambio queda en el registro de auditoría.",
  roles: {
    super: "Superadministrador",
    support_readonly: "Soporte (solo lectura)",
    billing: "Facturación",
  },
  roleHints: {
    super: "Todo: clientes, operaciones, métricas, el equipo; cambios en el panel de un cliente cuando el propietario lo permite.",
    support_readonly: "Clientes y salud de la plataforma; abre el panel de un cliente durante una hora, en solo lectura.",
    billing: "Clientes, su cuenta (prueba, descuentos, crédito, pagos manuales, plan), notas y métricas de crecimiento; nunca abre el panel de un cliente.",
  },
  you: "Tú",
  notSignedIn: "Todavía no ha iniciado sesión",
  addedBy: "Agregado por {name} el {date}",
  addedOn: "Agregado desde la página Equipo el {date}",
  bootstrapped: "Desde las listas PLATFORM_ADMIN_* el {date}",
  role: "Rol",
  roleFor: "Rol de {name}",
  changed: "Rol cambiado",
  remove: "Quitar",
  removeLabel: "Quitar a {name} del equipo",
  removeTitle: "¿Quitar a {name} del equipo de administración?",
  removeDescription: "Pierde el acceso a las páginas de administración en su próxima solicitud.",
  removed: "Quitado del equipo",
  add: "Agregar a una persona",
  addTitle: "Agregar a una persona al equipo de administración",
  addDescription:
    "Tendrá acceso a las páginas de administración la próxima vez que inicie sesión con este teléfono o correo, y deberá configurar una app de autenticación.",
  by: "Inicia sesión con",
  byPhone: "Número de teléfono",
  byEmail: "Correo",
  phone: "Número de teléfono",
  email: "Correo electrónico",
  added: "Agregado al equipo",
  lastSuper: "El equipo necesita al menos un superadministrador: primero dale el rol a otra persona.",
};
