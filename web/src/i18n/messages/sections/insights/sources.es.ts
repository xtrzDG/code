/** `sources.*` in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { sourcesEn } from "./sources.en";

export const sourcesEs: Translation<typeof sourcesEn> = {
  title: "De dónde llegaron los clientes",
  description: "Conversaciones, reservas y su valor por enlace, código QR, anuncio y línea telefónica.",
  periodLabel: "Periodo",
  periods: {
    "7d": "7 días",
    "30d": "30 días",
    "90d": "90 días",
  },
  caption: "Clientes por origen, {range}",
  columns: {
    source: "Origen",
    conversations: "Conversaciones",
    bookings: "Reservas",
    requests: "Solicitudes",
    value: "Valor",
  },
  untagged: "Sin etiqueta",
  other: { one: "{count} etiqueta más", other: "{count} etiquetas más" },
  phone: "Llamada al {number}",
  ad: "Anuncio",
  adWithId: "Anuncio {id}",
  total: "Total general",
  noValue: "—",
  share: "{percent} de las conversaciones",
  empty: {
    title: "No hay conversaciones en este periodo",
    description: "Los orígenes aparecen a medida que los clientes escriben y llaman.",
  },
  tagHint: "Dale a cada enlace y código QR su propia etiqueta en Canales → Compartir, y aquí aparecerá en su propia fila.",
  tagLink: "Etiqueta tus enlaces",
  loading: "Cargando los orígenes…",
};
