/** `adminReplySpeed.*` texts of the reply-speed card on the platform admin's client page, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminReplySpeedEn } from "./adminReplySpeed.en";

export const adminReplySpeedEs: Translation<typeof adminReplySpeedEn> = {
  title: "Velocidad de respuesta, 7 días",
  description: "Cuánto esperaron los clientes, desde su primer mensaje sin respuesta hasta la respuesta del asistente.",
  median: "Espera típica (mediana)",
  p95: "19 de cada 20 respuestas en menos de",
  replies: "Respuestas medidas",
  slowNote: "Más de una de cada veinte respuestas tardó más de 15 segundos. Revisa el proveedor del modelo y las herramientas del negocio.",
  empty: "No hay respuestas medidas en los últimos 7 días. Se miden las respuestas en el chat; las llamadas y el chat de prueba no.",
  tableCaption: "Velocidad de respuesta por canal",
  channel: "Canal",
  channelReplies: "Respuestas",
  channelMedian: "Mediana",
  channelP95: "95%",
  seconds: "{value} seg",
  minutes: "{value} min",
  issueLabel: "Respuestas lentas",
  fold: "Mediana {wait}",
};
