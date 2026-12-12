/** `reports.*` in Spanish: Overview → Reports (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { reportsEn } from "./reports.en";

export const reportsEs: Translation<typeof reportsEn> = {
  description: "Lo que hizo el asistente cada mes y cada semana, y los resúmenes que recibes sobre ello.",
  loading: "Cargando los informes…",
  opened: "Desde tu resumen",
  past: "Informes anteriores",
  kindLabel: "Tipo de informe",
  kinds: {
    monthly: "Mensual",
    weekly: "Semanal",
    daily: "Diario",
  },
  empty: {
    title: "Todavía no hay informes",
    monthly: "El primer informe mensual se genera el día 1 y trata sobre el mes anterior.",
    weekly: "Los resúmenes semanales se generan los lunes y tratan sobre la semana anterior.",
    daily: "Los resúmenes diarios se generan cada mañana para los dueños que los activaron.",
  },
  monthSoFar: {
    title: "Este mes hasta ahora",
    next: "El informe completo llega el {date}",
  },
  summary: {
    bookings: { one: "{count} reserva", other: "{count} reservas" },
    requests: { one: "{count} solicitud", other: "{count} solicitudes" },
  },
  delivery: {
    sent: { one: "Enviado a {count} dueño", other: "Enviado a {count} dueños" },
    quiet: "No enviado: periodo sin actividad",
    noRecipients: "Nadie lo tenía activado",
  },
  details: {
    toggle: "Todas las cifras",
    caption: "Las cifras del informe comparadas con el periodo anterior",
    measure: "Qué",
    change: "Cambio",
    before: "antes: {value}",
    noCheck: "No había un gasto promedio configurado, así que el informe no incluye una estimación en dinero.",
    ownerCheck: "Dinero estimado con tu gasto promedio de {money}.",
    typicalCheck: "Dinero estimado con el gasto promedio típico de {money} para tu tipo de negocio.",
    bookedPrices: "Dinero calculado con los precios de lo que se reservó.",
    mixedCheck: "Dinero calculado con los precios de lo que se reservó; las reservas sin precio cuentan con el gasto promedio de {money}.",
  },
  rows: {
    assistantBookings: "Reservas del asistente",
    estimate: "Valor (estimado)",
    staffTime: "Tiempo del personal ahorrado",
    afterHours: "Conversaciones fuera de horario",
    conversations: "Conversaciones",
    customerMessages: "Mensajes de clientes",
    assistantReplies: "Respuestas del asistente",
    calls: "Llamadas atendidas",
    bookings: "Todas las reservas",
    requests: "Solicitudes",
    handoffs: "Necesitaron a una persona",
  },
  duration: {
    hoursMinutes: "{hours} h {minutes} min",
    minutes: "{minutes} min",
  },
  digests: {
    title: "Tus resúmenes",
    description: "Lo que hizo el asistente, enviado en tu idioma con un enlace para volver aquí.",
    monthly: "Informe mensual",
    monthlyHint: "El día 1 a las 9:00, sobre el mes anterior",
    weekly: "Resumen semanal",
    weeklyHint: "Los lunes a las 9:00, sobre la semana anterior",
    daily: "Resumen diario",
    dailyHint: "Cada mañana a las 9:00, sobre el día anterior",
  },
};
