/** `waitlist.*` in Spanish: Bookings → Waitlist (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { waitlistEn } from "./waitlist.en";

export const waitlistEs: Translation<typeof waitlistEn> = {
  loading: "Cargando la lista de espera…",
  filters: {
    label: "Qué entradas",
    active: "En espera",
    booked: "Reservadas",
    ended: "Terminadas",
  },
  empty: {
    active: "Nadie está en espera",
    activeDescription:
      "Cuando un día está completo, el asistente le ofrece al cliente entrar en la lista de espera. Un lugar que se libera por una cancelación o un cambio se ofrece al primero al que le sirva.",
    booked: "Todavía no hay reservas de la lista de espera",
    bookedDescription: "Aquí aparecen, con su reserva, los clientes que aceptaron un lugar liberado.",
    ended: "Todavía no terminó nada",
    endedDescription: "Una entrada termina cuando el cliente dice que no, no responde a tiempo o el día ya pasó.",
  },
  customer: "Cliente",
  wants: "Quiere el {date}",
  window: {
    any: "a cualquier hora",
    between: "{from}–{to}",
    from: "desde las {from}",
    until: "hasta las {to}",
  },
  nights: { one: "{count} noche", other: "{count} noches" },
  status: {
    waiting: "En espera",
    offered: "Lugar apartado",
    booked: "Reservada",
    expired: "Terminada",
  },
  endReasons: {
    declined: "Rechazó el lugar",
    no_answer: "No respondió a tiempo",
    date_passed: "El día ya pasó",
    unreachable: "No se pudo contactar",
    removed: "Sacado de la lista",
  },
  offer: {
    held: "Apartado para el cliente: {place}, {time}",
    heldNoPlace: "Apartado para el cliente: {time}",
    until: "Hasta las {time}",
    minutesLeft: { one: "Queda {count} minuto", other: "Quedan {count} minutos" },
    answerDue: "Esperando la respuesta",
  },
  offerCount: { one: "Lugar ofrecido {count} vez", other: "Lugar ofrecido {count} veces" },
  joined: "Se anotó: {time}",
  booked: "Reservó: {time}",
  ended: "Terminó: {time}",
  openConversation: "Abrir la conversación",
  remove: "Sacar de la lista",
  removeTitle: "¿Sacar a {name} de la lista de espera?",
  removeBody: "No se le ofrecerá ningún lugar liberado. Un lugar apartado para este cliente ahora pasa al siguiente de la lista.",
  removeConfirm: "Sacar de la lista",
  removed: "Sacado de la lista de espera",
  timeZone: "Los horarios están en {timezone}.",
  settings: {
    title: "Configuración de la lista de espera",
    description:
      "Una reserva cancelada o cambiada libera un lugar: se aparta para el primer cliente al que le sirva y se le ofrece en su canal y en su idioma. Con un “sí” queda reservado.",
    toggle: "Usar lista de espera",
    off: "El asistente no ofrece la lista de espera. Los clientes que ya están en ella siguen hasta su día.",
    hold: "Apartar un lugar liberado durante",
    holdHint: "Si no hay respuesta en ese tiempo, el lugar pasa al siguiente de la lista.",
    holdOption: { one: "{count} minuto", other: "{count} minutos" },
    save: "Guardar",
    saved: "Configuración de la lista de espera guardada",
    ownersOnly: "Solo un dueño puede cambiar esta configuración.",
  },
};
