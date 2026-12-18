/** `palette.*` in Spanish: the command palette (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { paletteEn } from "./palette.en";

export const paletteEs: Translation<typeof paletteEn> = {
  title: "Buscar e ir",
  open: "Buscar",
  openTitle: "Buscar (Ctrl+K o ⌘K)",
  placeholder: "Busca un cliente, una conversación, una reserva o una página",
  groups: {
    navigation: "Ir a",
    customers: "Clientes",
    conversations: "Conversaciones",
    bookings: "Reservas",
  },
  searching: "Buscando…",
  noResults: "No se encontró nada para “{text}”.",
  resultCount: { one: "{count} resultado", other: "{count} resultados" },
  typeMore: "Escribe al menos dos letras para buscar clientes, conversaciones y reservas.",
  searchFailed: "La búsqueda no respondió; las páginas siguen aquí.",
  keys: "↑ ↓ para moverte · Enter para abrir · Esc para cerrar",
  unnamed: "Cliente sin nombre",
  conversationDetail: "{channel} · {date}",
  bookingDetail: "{date} · {guests}",
  partySize: { one: "{count} persona", other: "{count} personas" },
};
