/** `quickReplies.*` texts of Settings → Quick replies, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { quickRepliesEn } from "./quickReplies.en";

export const quickRepliesEs: Translation<typeof quickRepliesEn> = {
  description:
    "Las respuestas que tu equipo envía a menudo, listas en cada idioma de tu negocio. En una conversación, escribe / para insertar una: el nombre del cliente y su reserva se completan solos.",
  add: "Nueva respuesta rápida",
  loading: "Cargando respuestas rápidas…",
  emptyTitle: "Todavía no hay respuestas rápidas",
  emptyDescription: "Horario de atención, cómo llegar, “Le devolvemos la llamada”: escríbelas una vez y envíalas con dos toques.",
  listLabel: "Respuestas rápidas",
  languages: "Idiomas",
  variablesUsed: "Se completa con",
  edit: "Editar",
  editLabel: "Editar la respuesta rápida “{title}”",
  delete: "Eliminar",
  deleteLabel: "Eliminar la respuesta rápida “{title}”",
  confirmDelete: {
    title: "¿Eliminar esta respuesta rápida?",
    description: "“{title}” desaparece del selector para todo el equipo.",
    confirm: "Eliminar",
  },
  deleted: "Respuesta rápida eliminada",
  saved: "Respuesta rápida guardada",
  editor: {
    newTitle: "Nueva respuesta rápida",
    editTitle: "Editar respuesta rápida",
    description: "Escríbela en cada idioma que usan tus clientes. El personal ve el texto en el idioma de la conversación.",
    title: "Nombre",
    titleHint: "Lo que el equipo ve en el selector.",
    shortcut: "Atajo",
    shortcutHint: "Se escribe después de / en el cuadro de respuesta: letras, dígitos, - y _.",
    shortcutInvalid: "Usa solo letras, dígitos, - y _, sin espacios.",
    texts: "Texto",
    textIn: "Texto en {language}",
    textHint: "Deja un idioma vacío si no lo necesitas. Se necesita al menos un texto.",
    needOneText: "Escribe el texto en al menos un idioma.",
    insert: "Insertar",
    insertLabel: "Insertar {variable} en el texto en {language}",
    save: "Guardar",
    saving: "Guardando…",
    cancel: "Cancelar",
    length: "{count} / {max}",
  },
  variables: {
    name: "Nombre del cliente",
    booking_time: "Hora de la reserva",
    business_name: "Nombre del negocio",
  },
  errors: {
    shortcut_taken: "Otra respuesta rápida ya usa este atajo.",
    too_many_quick_replies: "Un negocio puede tener como máximo 100 respuestas rápidas. Elimina una que ya no uses.",
    unknown_variable: "Solo se pueden completar {name}, {booking_time} y {business_name}. Revisa las llaves en el texto.",
    duplicate_language: "Cada idioma puede tener un solo texto.",
  },
};
