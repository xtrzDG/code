/** `returnVisits.*` in Spanish: Bookings → Return visits (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { returnVisitsEn } from "./returnVisits.en";

export const returnVisitsEs: Translation<typeof returnVisitsEn> = {
  loading: "Cargando visitas de regreso…",
  rules: {
    rebook: "Una invitación a volver",
    recall: "Un recordatorio de que toca una revisión",
    pre_arrival: "Un mensaje antes de la llegada",
  },
  ruleHints: {
    rebook: "Se envía la cantidad de días elegida después de la última visita del cliente, salvo que ya haya vuelto a reservar.",
    recall: "Se envía la cantidad de días elegida después de la última visita, para una revisión o un servicio periódico.",
    pre_arrival: "Se envía la cantidad de días elegida antes de que empiece una reserva, con un recordatorio de la fecha.",
  },
  settings: {
    title: "Mensajes de visitas de regreso",
    description: "Un mensaje para que los clientes vuelvan, en el chat donde reservaron y en su idioma. No se envía nada hasta que lo actives.",
    toggle: "Enviar mensajes de visitas de regreso",
    rule: "Qué enviar",
    daysAfter: "Días después de la última visita",
    daysBefore: "Días antes de la llegada",
    suggested: {
      one: "Lo habitual en tu tipo de negocio: “{rule}” después de {count} día.",
      other: "Lo habitual en tu tipo de negocio: “{rule}” después de {count} días.",
    },
    suggestedBefore: {
      one: "Lo habitual en tu tipo de negocio: “{rule}” {count} día antes.",
      other: "Lo habitual en tu tipo de negocio: “{rule}” {count} días antes.",
    },
    useSuggested: "Usar esto",
    audience: "Quién puede recibirlo",
    audiences: {
      all_customers: "Todos los clientes que encuentre la regla",
      segment: "Solo los clientes de un segmento",
    },
    segment: "Segmento",
    chooseSegment: "Elige un segmento",
    noSegments: "Todavía no hay segmentos guardados.",
    toSegments: "Crea uno en Clientes → Segmentos",
    cap: "Máximo al mes",
    capHint: "Al llegar a este número, los mensajes se detienen por el resto del mes.",
    monthSent: { one: "{count} mensaje enviado este mes, de {cap}", other: "{count} mensajes enviados este mes, de {cap}" },
    consent:
      "Las invitaciones solo van a clientes que aceptaron recibir mensajes de marketing (Clientes → un cliente → Mensajes de marketing), y solo en el chat donde hicieron la reserva. Las reservas hechas por teléfono o en el chat del sitio web no reciben ninguna.",
    honours:
      "Nunca lo reciben los clientes que escribieron STOP, que están en la lista de no contactar o que están bloqueados. Un cliente recibe como máximo un mensaje así cada dos semanas, y ninguno después de volver a reservar.",
    whatsapp:
      "En WhatsApp, un cliente que no ha escrito en 24 horas recibe la plantilla aprobada de la plataforma para invitaciones y recordatorios; un mensaje antes de la llegada espera a que haya una conversación abierta.",
    save: "Guardar",
    saved: "Mensajes de visitas de regreso guardados",
    errors: {
      days: "Los días deben ser un número entero de 1 a 730.",
      cap: "El límite mensual debe ser un número entero de 1 a 2000.",
      segment: "Elige un segmento o escribe a todos los clientes que encuentre la regla.",
    },
  },
  recent: {
    title: "Los últimos 30 días",
    sent: "Enviados",
    booked: "Volvieron a reservar",
    skipped: "No enviados",
  },
  preview: {
    title: "Mensaje que reciben los clientes",
    description: "El mensaje en cada idioma de tu negocio. Las fechas que incluye son las de cada cliente.",
  },
  messages: {
    title: "Últimos mensajes",
    description: "Quién recibió un mensaje y quién volvió a reservar después.",
    empty: "Todavía no hay mensajes",
    emptyDescription: "Cuando los mensajes están activados, una revisión cada hora escribe a los clientes que corresponda.",
    customer: "Cliente",
    status: {
      sent: "Enviado",
      booked: "Volvió a reservar",
      skipped: "No enviado",
    },
    skipReasons: {
      opted_out: "pidió que no le escribieran",
      no_contact: "el cliente es desconocido o se borraron sus datos",
      no_channel: "el chat donde reservó no puede recibirlo",
      window_closed: "la ventana de 24 horas está cerrada y no hay plantilla",
    },
    notSentBecause: "No enviado: {reason}",
    sentAt: "Enviado {time}",
    bookedAt: "Reservó {time}",
    openConversation: "Abrir la conversación",
  },
};
