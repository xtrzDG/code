/** `privacyRetention.*` texts of Settings → Privacy → "How long data is kept", in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { privacyRetentionEn } from "./privacyRetention.en";

export const privacyRetentionEs: Translation<typeof privacyRetentionEn> = {
  title: "Cuánto tiempo se guardan los datos",
  description:
    "Los datos de los clientes se eliminan automáticamente cuando pasan estos plazos. El aviso de privacidad de tu chat alojado les indica a los clientes los mismos plazos.",
  conversations: {
    label: "Conversaciones",
    hint: "Se cuenta desde el último mensaje de una conversación. Después se eliminan sus mensajes, las notas del equipo, las transcripciones y las grabaciones de llamadas; las reservas y las solicitudes conservan solo lo que no es personal.",
  },
  modelRecords: {
    label: "Registros de las consultas del asistente a la IA",
    hint: "El texto exacto enviado al modelo de IA, guardado para revisar las respuestas. Se elimina aquí y en el registro de calidad (Langfuse). Como máximo 30 días.",
  },
  periods: {
    days: { one: "{count} día", other: "{count} días" },
    months: { one: "{count} mes", other: "{count} meses" },
    years: { one: "{count} año", other: "{count} años" },
    recommended: "{period} (recomendado)",
    maximum: "{period} (máximo)",
  },
  recordings: "Las grabaciones de llamadas se guardan durante {period}.",
  changeRecordings: "Cambiar en General",
  processorsTitle: "Copias en nuestros subencargados",
  processors: {
    langfuse: "Langfuse: registros de las consultas del asistente a la IA",
    elevenlabs: "ElevenLabs: llamadas telefónicas (audio y transcripción)",
  },
  processorsDeleted: "se eliminan junto con las nuestras, según estos plazos y cuando borras los datos de un cliente:",
  processorsNone:
    "Langfuse y ElevenLabs no se usan en esta plataforma, así que no guardan copias de los datos de tus clientes.",
  messagingApps:
    "Los chats de WhatsApp, Messenger, Instagram y Telegram se quedan en la app del cliente: esas plataformas solo permiten que el cliente los elimine.",
  lastCleanupTitle: "Última limpieza",
  lastCleanup: "{date}",
  nothingDue: "No había nada que eliminar.",
  noCleanupYet: "La primera limpieza se hace esta noche.",
  removed: { one: "{count} registro eliminado", other: "{count} registros eliminados" },
  counts: {
    deleted_messages: "mensajes",
    deleted_llm_turns: "registros de consultas a la IA",
    deleted_notes: "notas del equipo",
    deleted_media: "archivos de clientes",
    deleted_missed_calls: "llamadas perdidas",
    erased_calls: "llamadas",
    anonymized_leads: "solicitudes de clientes",
    anonymized_bookings: "reservas",
    anonymized_handoffs: "pases a una persona",
  },
  shorterTitle: "¿Eliminar esta noche los datos más antiguos?",
  shorterDescription:
    "Con plazos más cortos, la limpieza de esta noche elimina para siempre todo lo que los supere (conversaciones: {conversations}; registros de consultas a la IA: {modelRecords}). Esto no se puede deshacer.",
  shorterConfirm: "Acortar y eliminar",
  qualitySampling: {
    label: "Revisiones de calidad de conversaciones reales",
    hint: "Cada noche, el mismo proveedor de IA que escribe las respuestas puntúa una pequeña muestra de conversaciones terminadas (sin los chats de prueba), para que las respuestas flojas aparezcan en la calidad del asistente. Desactívalo para que las conversaciones de tus clientes queden fuera de estas revisiones.",
  },
};
