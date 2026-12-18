/** `topics.*` in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { topicsEn } from "./topics.en";

export const topicsEs: Translation<typeof topicsEn> = {
  title: "Sobre qué preguntan los clientes",
  description: "Los primeros mensajes de los últimos 30 días, agrupados por tema cada noche.",
  updated: "Agrupados el {date}",
  waiting: "Los temas aparecen después de la primera noche con conversaciones.",
  empty: "Todavía no ha escrito ningún cliente en los últimos 30 días.",
  conversations: { one: "{count} conversación", other: "{count} conversaciones" },
  unanswered: { one: "{count} sin respuesta", other: "{count} sin respuesta" },
  unansweredHint: "Preguntas que el asistente no supo responder: agrega una respuesta y podrá hacerlo.",
  addAnswer: "Agregar una respuesta",
  otherLanguages: "Otros idiomas",
  otherTopic: "Otras preguntas",
  languageLabel: "Idioma",
  loading: "Cargando los temas…",
};
