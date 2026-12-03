/** `platformStatus.*` texts of the public status page and the announcement banner, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { platformStatusEn } from "./platformStatus.en";

export const platformStatusEs: Translation<typeof platformStatusEn> = {
  title: "Estado de la plataforma",
  description: "Si los chats con clientes, los canales, las llamadas y el panel funcionan ahora mismo, y cómo fueron los últimos 90 días.",
  overall: {
    operational: "Todo funciona",
    maintenance: "Hay un mantenimiento planificado en curso",
    degraded: "Algunas partes van más lentas de lo normal",
    outage: "Algunas partes no funcionan en este momento",
    no_data: "Todavía no hay mediciones",
  },
  levels: {
    operational: "Funciona",
    maintenance: "Mantenimiento",
    degraded: "Lento",
    outage: "No funciona",
    no_data: "Sin datos",
  },
  components: {
    chat: "Chat del sitio web y página de chat",
    meta: "WhatsApp, Instagram y Messenger",
    telegram: "Telegram",
    voice: "Llamadas",
    cabinet: "Panel e inicio de sesión",
    payments: "Pagos y depósitos",
  },
  checkedAt: "Verificado: {time}",
  monitoringDelayed: {
    title: "Las verificaciones internas de la plataforma van con retraso",
    minutesAgo: {
      one: "La última verificación fue hace {count} minuto.",
      other: "La última verificación fue hace {count} minutos.",
    },
    at: "Última verificación: {time}",
    body: "Hasta que las verificaciones se pongan al día, nadie puede garantizar los niveles de abajo, así que los chats se muestran como más lentos.",
  },
  componentsTitle: "Partes de la plataforma",
  historyLabel: "{component}: los últimos 90 días",
  historyStart: "Hace 90 días",
  historyEnd: "Hoy",
  uptime: {
    one: "{share} sin problemas en {count} día",
    other: "{share} sin problemas en {count} días",
  },
  observingSince: "Observado desde el {date}",
  noHistory: "Todavía no hay días medidos",
  day: "{day}: {level}",
  announcementLevels: {
    info: "Comunicado",
    maintenance: "Mantenimiento",
    degraded: "Lentitud",
    outage: "Interrupción",
  },
  activeTitle: "Ahora",
  scheduled: "Planificado",
  starts: "Empieza: {time}",
  since: "Desde: {time}",
  expectedEnd: "Fin previsto: {time}",
  resolved: "Resuelto: {time}",
  updated: "Actualizado: {time}",
  affects: "Afecta a: {components}",
  pastTitle: "Incidentes pasados",
  pastEmpty: "No hubo incidentes en los últimos 90 días.",
  unreachable: {
    title: "No se puede cargar el estado",
    body: "Esta página no puede conectarse con la plataforma en este momento. Si los chats tampoco funcionan, escribe al soporte: el equipo ya está al tanto.",
  },
  selfMeasured: "La plataforma se verifica a sí misma cada cinco minutos; el equipo agrega lo que sabe.",
  openCabinet: "Abrir el panel",
  banner: {
    region: "Aviso de la plataforma",
    details: "Detalles",
    dismiss: "Ocultar",
  },
};
