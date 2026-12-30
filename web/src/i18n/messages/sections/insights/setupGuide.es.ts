/** `setupGuide.*` in Spanish: the setup guide card and milestones (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { setupGuideEn } from "./setupGuide.en";

export const setupGuideEs: Translation<typeof setupGuideEn> = {
  titleSetup: "Configura tu asistente",
  titleLive: "Atrae a los primeros clientes",
  descriptionSetup: "Cada paso se abre donde lo dejaste. El asistente responde a los clientes una vez publicado.",
  liveSince: "Responde a los clientes desde el {date}",
  minutesLeft: { one: "queda aproximadamente {count} minuto", other: "quedan aproximadamente {count} minutos" },
  continueSetup: "Seguir con la configuración",
  afterLaunchHint: "Después del lanzamiento: una prueba desde tu teléfono, un segundo canal y el enlace para los clientes.",
  minutes: "{count} min",
  optional: "opcional",
  skip: "Omitir",
  unskip: "Recuperar",
  skipLabel: "Omitir “{step}”",
  unskipLabel: "Recuperar “{step}”",
  status: {
    next: "Siguiente",
    skipped: "Omitido",
  },
  phone: {
    description: "Apunta la cámara de tu teléfono al código y escríbele al asistente como lo haría un cliente.",
    qrAlt: "Código QR de {link}",
    copyLink: "Copiar enlace",
    unavailable: "La página de chat está desactivada. Activa el chat del sitio web en Canales, o escribe desde tu teléfono a una app de mensajería conectada.",
    orTelegram: "O en Telegram:",
    listening: "Esperando tu mensaje…",
    hint: "El paso se completa cuando llega tu mensaje.",
    success: "Funciona: tu mensaje le llegó al asistente.",
    hide: "Ocultar",
  },
  finished: {
    title: "Todo listo",
    description: "El asistente responde a los clientes, y ellos saben dónde encontrarlo.",
    dismiss: "Ocultar esta tarjeta",
  },
  wins: {
    title: "Logros",
    first_conversation: "Primera conversación con un cliente",
    first_booking: "Primera reserva",
    first_after_hours_booking: "Primera reserva fuera de horario",
  },
  ring: {
    title: "Configuración",
    label: "Configuración: {percent}% completada",
    short: "{percent}%",
  },
  celebrations: {
    first_conversation: {
      title: "Te escribió el primer cliente",
      description: "El asistente respondió. La conversación está en la bandeja de entrada.",
    },
    first_booking: {
      title: "La primera reserva",
      description: "El asistente tomó una reserva por su cuenta.",
    },
    first_after_hours_booking: {
      title: "Una reserva con el negocio cerrado",
      description: "Un cliente reservó fuera de horario, y nadie tuvo que contestar.",
    },
    openInbox: "Abrir la bandeja de entrada",
    openBookings: "Abrir las reservas",
    close: "Cerrar",
  },
};
