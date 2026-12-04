/** `inboxCard.*` in Spanish: the conversation card in the inbox (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { inboxCardEn } from "./inboxCard.en";

export const inboxCardEs: Translation<typeof inboxCardEn> = {
  back: "Volver a la bandeja de entrada",
  openDetails: "Detalles",
  openDetailsOf: "Detalles de la conversación con {name}",
  openNotes: "Notas",
  openNotesCount: {
    one: "Notas ({count})",
    other: "Notas ({count})",
  },
  panelLabel: "Sobre esta conversación",
  panelTabs: "Secciones del panel",
  messageContext: {
    story_reply: "Respuesta a tu historia",
    story_mention: "Mención en la historia del cliente",
  },
  offeredChoices: "Opciones ofrecidas",
  actions: {
    label: "Acciones rápidas",
    resolve: "Resolver",
    resolveHint: "El asistente vuelve a responder a este cliente",
    call: "Llamar",
    callLabel: "Llamar al {phone}",
    book: "Reservar",
  },
  work: {
    needsPerson: "Necesita a una persona",
    request: "Solicitud",
    requestStatus: "Estado de la solicitud",
    since: "desde {time}",
  },
  details: {
    customer: "Cliente",
    channel: "Canal",
    language: "Idioma",
    started: "Inicio",
    lastMessage: "Último mensaje",
  },
  technical: {
    title: "Detalles técnicos",
    hint: "Lo que hay detrás de las respuestas: la actualización del asistente que las dio, sus consultas exactas a los datos del negocio, los tokens y el costo de la IA.",
    tokens: "Tokens usados",
    cost: "Costo de la IA",
    version: "Actualización del asistente",
    message: "Detalles técnicos de este mensaje",
  },
  notes: {
    title: "Notas",
    hint: "Solo las ve tu equipo",
    description: "Las notas se quedan dentro de tu equipo: el cliente y el asistente nunca las ven.",
    placeholder: "Qué se prometió, quién devuelve la llamada, qué recordar…",
    add: "Agregar nota",
    adding: "Guardando…",
    added: "Nota guardada. Solo la ve tu equipo.",
    unknownAuthor: "Antiguo miembro del equipo",
    delete: "Eliminar nota",
    confirmDelete: {
      title: "¿Eliminar esta nota?",
      description: "Desaparece para todo el equipo.",
      confirm: "Eliminar",
    },
    deleted: "Nota eliminada",
    empty: "Todavía no hay notas. Una nota ayuda a quien venga después: qué se prometió, quién devuelve la llamada.",
    loading: "Cargando notas…",
    length: "{count} / {max}",
  },
  quickReplies: {
    open: "Respuestas rápidas",
    hint: "Escribe / para usar respuestas rápidas",
    listLabel: "Respuestas rápidas",
    loading: "Cargando respuestas rápidas…",
    empty: "Todavía no hay respuestas rápidas.",
    emptyOwner: "Crea las respuestas que envías seguido en Configuración → Respuestas rápidas.",
    manage: "Administrar respuestas rápidas",
    noMatch: "Ninguna respuesta rápida coincide con “/{query}”.",
    missing: "Completa antes de enviar:",
    fillFieldLabel: "Valor de {variable}",
    fill: "Completar",
    placeholdersLeft: "Completa las partes entre llaves antes de enviar: {variables}.",
    variables: {
      name: "nombre del cliente",
      booking_time: "hora de la reserva",
      business_name: "nombre del negocio",
    },
  },
  composer: {
    placeholder: "Escríbele al cliente…",
    sendLabel: "Enviar",
  },
  request: {
    updated: "Solicitud: {status}",
  },
  resolveConfirm: {
    title: "¿Marcar como resuelta?",
    description: "{name}: el asistente vuelve a responder a este cliente.",
    confirm: "Resolver",
  },
  resolved: "Marcada como resuelta. El asistente vuelve a responder a este cliente.",
  reopened: "La conversación vuelve a esperar a una persona. El asistente no responde hasta que se resuelva.",
};
