/** `dataExports.*` texts of the full data export and the CSV buttons, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dataExportsEn } from "./dataExports.en";

export const dataExportsEs: Translation<typeof dataExportsEn> = {
  csv: {
    button: "Exportar CSV",
    bookingsHint: "Las reservas que muestran los filtros, como hoja de cálculo (CSV)",
    inboxLabel: "Exportar estas conversaciones como CSV",
    inboxHint: "La vista y el canal elegidos, con todos los mensajes",
    tableLabel: "Descargar {table} como CSV",
    saved: "El archivo se descargó",
    tables: {
      bookings: "Reservas",
      leads: "Solicitudes",
      contacts: "Clientes",
      conversations: "Conversaciones",
      audit_log: "Registro de actividad",
    },
  },
  full: {
    title: "Exporta tus datos",
    description:
      "Todo lo que se guarda de tu negocio en un solo archivo ZIP: clientes, conversaciones con cada mensaje, llamadas, reservas, solicitudes, servicios, llamadas perdidas, comentarios y el registro de actividad, en JSON y como hojas de cálculo (CSV).",
    start: "Preparar exportación completa",
    started: "Se está preparando la exportación",
    working: "Preparando el archivo. Tarda unos minutos; puedes salir de esta página y volver después.",
    history: "Exportaciones recientes",
    empty: "Todavía no hay exportaciones. Prepara una cuando necesites una copia de tus datos.",
    requested: "Solicitada el {date}",
    readyUntil: "Se conserva hasta el {date}",
    download: "Descargar ZIP",
    downloadLabel: "Descargar ZIP de la exportación solicitada el {date}",
    downloadStarted: "La descarga comenzó",
    downloadsLeft: { one: "Queda {count} de {total} descargas", other: "Quedan {count} de {total} descargas" },
    usedUp: "Esta exportación ya se descargó tres veces. Prepara una nueva para otra copia.",
    gone: "Esta exportación ya no se conserva. Prepara una nueva.",
    sizeKb: "{size} KB",
    sizeMb: "{size} MB",
    records: { one: "{count} registro", other: "{count} registros" },
    failed: "No se pudo crear el archivo. Vuelve a prepararlo; si vuelve a fallar, escribe a soporte.",
    status: {
      queued: "En espera",
      running: "Preparando",
      ready: "Lista",
      expired: "Eliminada",
      failed: "Fallida",
    },
    linkNote:
      "Cada descarga crea un enlace de un solo uso que funciona durante 10 minutos y solo para ti. Una exportación se puede descargar tres veces en un día, y se avisa a todos los dueños de quién la descargó, desde qué dispositivo y desde qué dirección.",
    erasedNote: "Los clientes cuyos datos se eliminaron no aparecen en ninguna exportación.",
  },
  tables: {
    title: "Tablas como hojas de cálculo",
    description:
      "Una tabla en CSV, para Excel, Numbers o Google Sheets. Reservas y la bandeja de entrada también se exportan con los filtros que elijas allí.",
  },
};
