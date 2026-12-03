/** `helpCenter.*` texts of the help center and the support panel, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { helpCenterEn } from "./helpCenter.en";

export const helpCenterEs: Translation<typeof helpCenterEn> = {
  title: "Ayuda",
  description: "Guías breves para cada parte del panel.",
  searchFieldLabel: "Buscar en la ayuda",
  searchPlaceholder: "Telegram, reserva, factura…",
  search: "Buscar",
  clearSearch: "Borrar la búsqueda",
  results: {
    one: "{count} artículo encontrado",
    other: "{count} artículos encontrados",
  },
  noResults: "No encontramos nada para “{query}”. Prueba con otra palabra.",
  topics: {
    getting_started: "Primeros pasos",
    channels: "Canales",
    daily_work: "Trabajo diario",
    account: "Cuenta y facturación",
  },
  allArticles: "Todos los artículos",
  related: "Lee también",
  otherLanguage: "Este artículo todavía no está traducido, así que se muestra en {language}.",
  pageHelp: "Ayuda para esta página",
  drawerTitle: "Ayuda",
  openInCenter: "Abrir en el centro de ayuda",
  back: "Volver",
  stillStuck: "¿Sigues con dudas?",
  stillStuckLead: "Escríbenos: te responde una persona del equipo.",
  noSupportLead: "Revisa el estado de la plataforma: cuando algo no funciona para nadie, el equipo ya está trabajando en ello.",
  tipsAgain: "Volver a mostrar los consejos",
  tipsShown: "Los consejos volverán a aparecer en las páginas Bandeja de entrada, Asistente y Canales.",
  opensInNewTab: "se abre en una pestaña nueva",
  support: {
    title: "Ayuda y soporte",
    center: "Centro de ayuda",
    whatsNew: "Novedades",
    unread: {
      one: "{count} nueva",
      other: "{count} nuevas",
    },
    status: "Estado de la plataforma",
    contact: "Escribir a soporte",
    whatsapp: "WhatsApp",
    telegram: "Telegram",
    email: "Correo electrónico",
  },
};
