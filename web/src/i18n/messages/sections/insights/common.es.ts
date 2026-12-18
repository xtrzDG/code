/** `insightsCommon.*` in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { insightsCommonEn } from "./common.en";

export const insightsCommonEs: Translation<typeof insightsCommonEn> = {
  loadingMore: "Cargando…",
  showMore: "Mostrar más",
  includeTest: "Incluir actividad de prueba",
  includeTestHint: "Del chat de prueba y de las verificaciones",
  testBadge: "Prueba",
  afterHours: "Fuera de horario",
  unknownCustomer: "Cliente sin nombre",
  callPhone: "Llamar al {phone}",
  openConversation: "Abrir la conversación",
  noMatchesTitle: "Nada coincide con los filtros",
  noMatchesDescription: "Cambia o borra los filtros para ver más.",
  copy: "Copiar",
  copied: "Copiado al portapapeles",
  copyFailed: "No se pudo copiar. Selecciona el texto y cópialo a mano.",
  customerMessage: {
    title: "Mensaje para el cliente",
    description: "Desde aquí el asistente no envía este texto por sí solo. Envíaselo tú al cliente por el canal en el que hablan.",
  },
  channels: {
    phone: "Teléfono",
    whatsapp: "WhatsApp",
    instagram: "Instagram",
    messenger: "Messenger",
    telegram: "Telegram",
    web_chat: "Chat del sitio web",
    viber: "Viber",
    owner_test: "Chat de prueba",
  },
};
