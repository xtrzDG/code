/** `segments.*` in Spanish: Customers → Segments (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { segmentsEn } from "./segments.en";

export const segmentsEs: Translation<typeof segmentsEn> = {
  loading: "Cargando segmentos…",
  new: "Nuevo segmento",
  empty: "Todavía no hay segmentos",
  emptyDescription: "Guarda un grupo de clientes, por ejemplo los habituales que no han vuelto en 60 días, y descárgalo para una campaña.",
  limit: "Un negocio puede tener como máximo 50 segmentos. Elimina uno para guardar otro.",
  members: "Clientes",
  noMembers: "Por ahora nadie coincide con este segmento.",
  export: "Descargar CSV",
  exportHint: "Los clientes del segmento con sus teléfonos, canales, etiquetas y reservas, para una campaña en otra herramienta.",
  edit: "Editar",
  delete: "Eliminar",
  deleteTitle: "¿Eliminar el segmento “{name}”?",
  deleteBody: "Solo se eliminan las reglas guardadas; ningún cliente cambia.",
  deleted: "Segmento eliminado",
  saved: "Segmento guardado",
  editor: {
    newTitle: "Nuevo segmento",
    editTitle: "Editar el segmento",
    name: "Nombre",
    namePlaceholder: "p. ej., Sin volver en 60 días",
    rules: "Quiénes forman parte",
    rulesHint: "Se debe cumplir cada regla que completes. Los clientes bloqueados o con datos eliminados nunca forman parte.",
    tag: "Etiqueta",
    anyTag: "Cualquier etiqueta",
    lastVisit: "Última visita hace más de … días",
    minBookings: "Al menos … reservas",
    maxBookings: "Como máximo … reservas",
    vipOnly: "Solo clientes VIP",
    save: "Guardar segmento",
  },
  errors: {
    name: "Ponle un nombre al segmento (hasta 60 caracteres).",
    days: "Los días deben ser un número entero de 1 a 3650.",
    bookings: "Las reservas deben ser un número entero de 0 a 10000.",
    minMax: "“Al menos” no puede ser mayor que “como máximo”.",
  },
  preview: {
    counting: "Contando…",
    count: { one: "{count} cliente coincide", other: "{count} clientes coinciden" },
    atLeast: { one: "Al menos {count} cliente coincide", other: "Al menos {count} clientes coinciden" },
    none: "Todavía nadie coincide.",
  },
  summary: {
    everyone: "Todos los clientes",
    tag: "etiqueta “{tag}”",
    lastVisit: { one: "última visita hace más de {count} día", other: "última visita hace más de {count} días" },
    minBookings: { one: "al menos {count} reserva", other: "al menos {count} reservas" },
    maxBookings: { one: "como máximo {count} reserva", other: "como máximo {count} reservas" },
    vipOnly: "solo VIP",
  },
};
