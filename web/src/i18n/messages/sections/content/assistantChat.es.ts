/** `assistantChat.*` in Spanish: the test chat (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantChatEn } from "./assistantChat.en";

export const assistantChatEs: Translation<typeof assistantChatEn> = {
  chat: {
    newConversation: "Nueva conversación",
    logLabel: "Conversación de prueba",
    emptyTitle: "Empieza una conversación de prueba",
    emptyDescription: "Pregunta lo que preguntan tus clientes, en cualquier idioma. O prueba una de estas:",
    suggestions: {
      hours: "¿Qué horario tienen?",
      price: "¿Cuánto cuesta?",
      booking: "Quiero reservar para mañana a las 7 de la tarde para 4 personas",
      human: "¿Puedo hablar con una persona?",
    },
    typing: "El asistente está escribiendo…",
    choicesLabel: "Respuestas para tocar",
    inputLabel: "Mensaje",
    placeholder: "Escribe un mensaje…",
    inputHint: {
      one: "Enter envía, Shift+Enter agrega una línea. Hasta {count} carácter.",
      other: "Enter envía, Shift+Enter agrega una línea. Hasta {count} caracteres.",
    },
    send: "Enviar",
    failed: "No se envió.",
    silent: "El asistente no responde: la conversación se pasó a una persona.",
    handedOffTitle: "Pasada a una persona",
    handedOffDescription: "En un chat real ahora respondería tu personal, así que el asistente no interviene. Empieza una conversación nueva para seguir probando.",
    guardRewritten: "Cifras verificadas y corregidas",
    guardHandedOff: "Pasada a una persona: duda sobre una cifra",
    handedOff: "Pasada a una persona",
    bookingsCreated: { one: "Reserva de prueba creada", other: "{count} reservas de prueba creadas" },
    leadsCreated: { one: "Solicitud de prueba creada", other: "{count} solicitudes de prueba creadas" },
    toolCalls: { one: "{count} llamada a herramienta", other: "{count} llamadas a herramientas" },
    toolError: "Error de la herramienta",
    toolInput: "Entrada",
    toolResult: "Resultado",
    noVersionsTitle: "Todavía no hay nada que probar",
    noVersionsDescription: "Aplica tus cambios para preparar la primera actualización del asistente y luego habla con él aquí.",
    errors: {
      service: "El modelo de lenguaje no está disponible en este momento. Vuelve a intentarlo en un minuto.",
    },
  },
};
