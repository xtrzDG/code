/** `customerMemory.*` texts of Settings → General's customer memory card, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { customerMemoryEn } from "./customerMemory.en";

export const customerMemoryEs: Translation<typeof customerMemoryEn> = {
  title: "Memoria de clientes",
  description:
    "El asistente reconoce a los clientes que vuelven: los saluda, conoce sus próximas reservas y sus solicitudes abiertas, y recuerda de qué trataron las conversaciones anteriores.",
  remember: {
    label: "Recordar a los clientes que vuelven",
    hint: "Dos horas después de que una conversación se quede en silencio, se guarda un breve resumen. Si la desactivas, no se escriben resúmenes y cada conversación empieza de cero.",
  },
  notes: {
    label: "Compartir las notas del equipo con el asistente",
    hint: "Las notas internas sobre las últimas conversaciones del cliente se suman a la memoria. El asistente nunca se las cita al cliente.",
    needsMemory: "Primero activa la memoria de clientes.",
  },
  remembers: {
    title: "Lo que recuerda el asistente",
    visits: "Con qué frecuencia escribió el cliente y cuándo vino por última vez",
    summaries: "De qué trataron sus tres conversaciones más recientes",
    bookings: "Sus próximas reservas y las solicitudes que tu equipo todavía no ha cerrado",
  },
  bookingsQuestion:
    "En cualquier canal, los clientes también pueden preguntar “¿A qué hora es mi reserva?”: el asistente busca sus propias reservas.",
  privacy:
    "La memoria nunca pasa a otro negocio. Borrar los datos de un cliente en Configuración → Privacidad también borra lo que el asistente recordaba de él.",
  ownerOnly: "Solo un dueño puede cambiar esto.",
  turnedOn: "El asistente recuerda a los clientes que vuelven",
  turnedOff: "La memoria de clientes está desactivada",
  notesShared: "Ahora el asistente lee las notas del equipo",
  notesHidden: "Las notas del equipo se quedan en el equipo",
};
