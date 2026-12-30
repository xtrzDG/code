/** `coachMarks.*` texts of the one-time tips, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { coachMarksEn } from "./coachMarks.en";

export const coachMarksEs: Translation<typeof coachMarksEn> = {
  label: "Consejo",
  gotIt: "Entendido",
  readGuide: "Leer la guía",
  inbox: {
    title: "La bandeja de entrada de tu equipo",
    body: "Las conversaciones que necesitan a una persona van primero. Abre una para responder, asignársela a un compañero o dejar una nota que solo ve el equipo.",
  },
  assistant: {
    title: "Prueba aquí tu asistente primero",
    body: "Escribe como lo haría un cliente. Lo que le enseñas al asistente aparece aquí antes de que les llegue a los clientes.",
  },
  channels: {
    title: "Conéctate donde te escriben tus clientes",
    body: "Empieza por el canal que más usan tus clientes. Cada tarjeta indica si funciona y cuándo llegó el último mensaje.",
  },
};
