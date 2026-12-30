/** `publicDemo.*` texts of the landing page's live demo chat, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { publicDemoEn } from "./publicDemo.en";

export const publicDemoEs: Translation<typeof publicDemoEn> = {
  label: "Demo en vivo del asistente",
  badge: "Demo en vivo",
  sampleBadge: "Ejemplo",
  footer: "Demo: no se reserva nada de verdad · no compartas datos personales",
  pick: "Tipo de negocio",
  place: "{niche} · {city}",
  greeting: "¡Hola! Soy el asistente de IA de {business}. Pregúntame lo que preguntarían tus clientes: precios, horario de atención, una reserva.",
  starters: "Prueba a preguntar",
  genericStarters: {
    hours: "¿Qué horario tienen?",
    prices: "¿Cuánto cuesta?",
    place: "¿Dónde están ubicados?",
  },
  inputLabel: "Tu mensaje al asistente de demostración",
  placeholder: "Escribe como lo haría un cliente…",
  send: "Enviar",
  typing: "El asistente está escribiendo…",
  restart: "Empezar de nuevo",
  you: "Tú",
  assistant: "Asistente",
  outcomes: {
    booking: "Aquí se crearía una reserva",
    request: "Aquí la solicitud le llegaría a tu encargado",
    handoff: "Aquí la conversación pasaría a una persona",
  },
  messagesLeft: {
    one: "Te queda {count} mensaje en esta hora",
    other: "Te quedan {count} mensajes en esta hora",
  },
  failures: {
    limit: "La demo recibió muchos mensajes. Vuelve a intentarlo en un rato o crea tu propio asistente: lleva unos diez minutos.",
    unavailable: "Esta demo está en pausa en este momento. Prueba otro tipo de negocio.",
    offline: "Sin conexión. Revisa tu internet e inténtalo de nuevo.",
    failed: "El mensaje no se envió. Inténtalo de nuevo.",
  },
  cta: "Crear el mío",
};
