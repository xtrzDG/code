/** `updates.*` in Spanish: owner checks in an update, drafts and the test chat target (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { updatesEn } from "./updates.en";

export const updatesEs: Translation<typeof updatesEn> = {
  expectation: {
    must_mention: "la respuesta debe mencionar “{text}”",
    must_not_mention: "la respuesta no debe mencionar “{text}”",
    must_hand_off: "la respuesta debe pasar al cliente a una persona",
    must_create_lead: "la respuesta debe registrar una solicitud",
  },
  failed: {
    one: "Tu verificación no se superó: “{question}” — {expectation}",
    many: {
      one: "{count} de tus verificaciones no se superó",
      other: "{count} de tus verificaciones no se superaron",
    },
    rest: "Todo lo demás se superó. Los clientes siguen recibiendo las respuestas anteriores hasta que se supere la verificación.",
    result: "Tu verificación no se superó",
    openCheck: "Abrir la verificación",
    fixAnswer: "Corregir la respuesta",
    answered: "El asistente respondió",
    applyAfterFix: "Aplicar cambios",
  },
  pending: {
    checksTitle: "Tus verificaciones",
    checksHint: "La actualización hace primero estas preguntas. Si una no se supera, los clientes siguen recibiendo las respuestas anteriores.",
    added: "Nueva verificación: “{question}”",
    changed: "Verificación cambiada: “{question}”",
    draftsTitle: "Borradores",
    draftsHint: "Preparados a mano y nunca entregados a los clientes. Si descartas uno, tus cambios se conservan.",
    draft: "Borrador del {date}",
    open: "Abrir",
    discard: "Descartar",
    discardLabel: "Descartar el borrador del {date}",
    discardTitle: "¿Descartar este borrador?",
    discardDescription: "Los clientes nunca lo recibieron. Tus cambios se conservan: el próximo “Aplicar cambios” parte de ellos.",
    discarded: "Borrador descartado",
    onlyDrafts: "Todo lo que cambiaste ya les llega a los clientes. Quedó un borrador:",
  },
  checkNow: {
    savedTitle: "Verificación guardada",
    action: "Verificar ahora",
    actionLabel: "Verificar ahora: “{question}”",
    checking: "Verificando…",
    hint: "Una conversación de prueba con lo que reciben ahora los clientes.",
    passed: "Superada con lo que reciben ahora los clientes.",
    failed: "No superada con lo que reciben ahora los clientes.",
    errored: "La verificación no pudo terminar. Vuelve a intentarlo en un minuto.",
    notLive: "Todavía no les llega nada a los clientes: la verificación se hará con el primer “Aplicar cambios”.",
    limited: "Hiciste muchas verificaciones en esta hora. Vuelve a intentarlo más tarde.",
    checkedAt: "Verificada el {date}",
  },
  language: {
    auto: "El idioma de la pregunta",
  },
  chat: {
    target: "Hablar con",
    live: "Lo que reciben ahora los clientes",
    changes: "Con tus cambios",
    history: "Del Historial: actualización {number}",
    noteLive: "Hablas con lo que reciben ahora los clientes. Las conversaciones de prueba no llegan a clientes, personal ni facturación.",
    noteChanges: "Hablas con el asistente con tus últimos cambios, antes de que les lleguen a los clientes. Las conversaciones de prueba no llegan a clientes, personal ni facturación.",
    noteHistory: "Hablas con una actualización del Historial. Las conversaciones de prueba no llegan a clientes, personal ni facturación.",
  },
  publishGate: {
    adminOnly: "Solo para administradores de la plataforma",
  },
};
