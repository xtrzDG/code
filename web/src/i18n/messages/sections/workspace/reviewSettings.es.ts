/** `reviewSettings.*` texts of Settings → Reviews, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { reviewSettingsEn } from "./reviewSettings.en";

export const reviewSettingsEs: Translation<typeof reviewSettingsEn> = {
  description: "Pregunta a tus clientes cómo les fue en su visita, invita a todos a dejarte una reseña en Google y mira lo que respondieron.",
  stats: {
    title: "Últimos 30 días",
    description: "Clientes a los que preguntamos por su visita, y lo que respondieron.",
    asked: "Consultados",
    answered: "Respondieron",
    answeredShare: "{percent} de los consultados",
    average: "Calificación media",
    averageValue: "{score} de 5",
    noAverage: "Todavía no hay calificaciones",
    opened: "Abrieron el enlace de reseña",
    notTracked: "No se cuenta en esta plataforma",
    scores: "Calificaciones",
    scoreRow: { one: "{score} estrella: {count}", other: "{score} estrellas: {count}" },
    notAsked: "No consultados: {count}",
    notDelivered: "No entregados: {count}",
  },
  feedback: {
    title: "Opiniones después de las visitas",
    description:
      "Después de una visita completada, le pedimos al cliente que la califique del 1 al 5, en la app de mensajería que usó y en su idioma. La plataforma responde sola a la calificación: le da las gracias y le envía tu enlace de reseña.",
    toggle: "Preguntar a los clientes cómo les fue en su visita",
    turnedOff: "Ya no se pregunta a los clientes por su visita",
    delay: "Cuándo preguntar",
    delayHint: "Se cuenta desde el final de la reserva.",
    delayMinutes: { one: "{count} minuto después de la visita", other: "{count} minutos después de la visita" },
    delayHours: { one: "{count} hora después de la visita", other: "{count} horas después de la visita" },
    delayDays: { one: "{count} día después de la visita", other: "{count} días después de la visita" },
    template: "Nombre de la plantilla de WhatsApp",
    templateHint:
      "Para clientes de WhatsApp que no han escrito en 24 horas: la plantilla de utilidad aprobada en tu número (letras latinas minúsculas, dígitos y guiones bajos).",
    templateInvalid: "Usa solo letras latinas minúsculas, dígitos y guiones bajos.",
    readiness: {
      off: "Las solicitudes de opinión están desactivadas.",
      everywhere: "Se pregunta a los clientes en Telegram, WhatsApp, Messenger e Instagram; los clientes de WhatsApp sin escribir desde hace un día reciben tu plantilla.",
      window: "Se pregunta a los clientes dentro de las 24 horas siguientes a su último mensaje; los clientes de WhatsApp sin escribir desde hace más tiempo se omiten hasta que configures la plantilla.",
    },
    whatsappMissing: "WhatsApp no está conectado.",
    connectWhatsapp: "Conectar WhatsApp",
    rules:
      "Se pregunta una sola vez por cada visita, y a cada cliente como máximo una vez al día. Los clientes que respondieron STOP no reciben solicitudes. Una calificación de 3 o menos también va a Bandeja de entrada → Necesita a una persona, para que alguien se comunique.",
  },
  link: {
    title: "Enlace de reseñas de Google",
    description:
      "Todos los que responden reciben este enlace con el agradecimiento, sea cual sea su calificación: invitar solo a los clientes satisfechos va contra las reglas de Google.",
    label: "Enlace a tu página de reseñas de Google",
    hint: "En tu Perfil de Negocio de Google, elige “Pedir reseñas” y copia el enlace.",
    invalid: "Escribe un enlace completo que empiece con https://",
    tracked: "Lo enviamos a través de la dirección corta de la plataforma para contar cuántos clientes lo abren.",
    missing: "Sin enlace, los clientes solo reciben un agradecimiento.",
  },
  template: {
    title: "Texto de la plantilla",
    description:
      "Crea en Meta Business Manager una plantilla de utilidad de WhatsApp con este texto, con una traducción por idioma; su único parámetro es el nombre de tu negocio. Los clientes la reciben en su idioma, o en inglés si no hay traducción.",
    body: "Texto para la plantilla",
  },
  requests: {
    title: "Últimas solicitudes",
    description: "Las últimas 20 visitas por las que preguntamos, y lo que respondieron los clientes.",
    empty: "Todavía no hay solicitudes",
    emptyDescription: "Cuando las opiniones están activadas, se pregunta a los clientes después de sus visitas.",
    customer: "Cliente",
    visitEnded: "Visita terminada {time}",
    rating: "Calificó con {score} de 5",
    openedLink: "Abrió el enlace de reseña",
    openConversation: "Abrir la conversación",
    notAskedBecause: "No se preguntó: {reason}",
    statuses: {
      sent: "Esperando respuesta",
      answered: "Respondida",
      skipped: "No se preguntó",
      failed: "No entregada",
    },
    skipReasons: {
      opted_out: "el cliente respondió STOP",
      no_contact: "se borraron los datos del cliente",
      no_channel: "no hay una app de mensajería a la que escribir",
      window_closed: "después de 24 horas, WhatsApp exige la plantilla aprobada",
      already_asked: "ya se preguntó hoy",
      daily_limit: "se alcanzó el límite diario de mensajes",
    },
  },
};
