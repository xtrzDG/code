/** `tunnelOffer.*` texts of the offer, hours and bookings steps, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { tunnelOfferEn } from "./tunnelOffer.en";

export const tunnelOfferEs: Translation<typeof tunnelOfferEn> = {
  offer: {
    title: "¿Qué ofreces?",
    text: "Agrega lo que vendes, con precios. El asistente solo da los precios que estén aquí.",
    importFrom: "Importar desde una web o un menú",
    sourcesLabel: "Cómo agregarlos",
    sources: {
      type: "Escribirlos a mano",
      website: "Desde tu sitio web",
      menu: "Desde una foto o un archivo del menú",
    },
    tableLabel: "Tu oferta",
    name: "Nombre",
    namePlaceholder: "Lo que los clientes pueden pedir o reservar",
    price: "Precio, {currency}",
    pricePlaceholder: "0",
    suggestion: "Sugerido",
    suggestionsHint: "Las filas sugeridas solo se guardan cuando les pones un precio. Quita las que no ofreces.",
    addRow: "Agregar una fila",
    removeRow: "Quitar {name}",
    removeEmpty: "Quitar esta fila",
    rowMenu: "Más opciones para {name}",
    rowSaving: "Guardando…",
    rowSaved: "Guardado",
    rowFailed: "No se guardó",
    priced: {
      one: "{count} elemento con precio",
      other: "{count} elementos con precio",
    },
    importedTitle: {
      one: "{count} elemento agregado de tu importación",
      other: "{count} elementos agregados de tu importación",
    },
    importHint: "Lo leemos y te mostramos lo que encontramos. No se guarda nada antes de que lo revises.",
  },
  hours: {
    title: "¿Cuándo abres?",
    text: "Te sugerimos el horario habitual para tu tipo de negocio. Cambia lo que sea distinto.",
    hoursLabel: "Horario de atención",
    bookingsTitle: "¿Cómo funcionan las reservas?",
    slot: "Una visita dura",
    partySize: "Máximo de personas por reserva",
    notice: "Reservar con al menos",
    noticeNone: "Sin anticipación necesaria",
    cancellation: "Regla de cancelación",
    cancellationHint: "Los clientes la oyen cuando reservan o cancelan.",
    resourceTitle: "Qué reservan los clientes",
    resourceHint: "Puedes agregar más después en Asistente → Conocimiento.",
    resourceName: "Nombre",
    resourceCount: "Cuántos",
    resourceCapacity: "Personas en cada uno",
    minutes: {
      one: "{count} minuto",
      other: "{count} minutos",
    },
    hoursCount: {
      one: "{count} hora",
      other: "{count} horas",
    },
    noticeHours: {
      one: "{count} hora de anticipación",
      other: "{count} horas de anticipación",
    },
    noticeDays: {
      one: "{count} día de anticipación",
      other: "{count} días de anticipación",
    },
    noticeMinutes: {
      one: "{count} minuto de anticipación",
      other: "{count} minutos de anticipación",
    },
    errors: {
      noHours: "Abre al menos un día.",
      partySize: "Escribe un número entero desde 1.",
      resourceName: "Indica qué reservan los clientes.",
      capacity: "Escribe un número entero desde 1.",
      unitCount: "Escribe un número entero desde 1.",
    },
  },
};
