/** `widgetSites.*` texts of Channels → Website chat → the websites allowed to show the chat, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { widgetSitesEn } from "./widgetSites.en";

export const widgetSitesEs: Translation<typeof widgetSitesEn> = {
  title: "Sitios web que pueden mostrar el chat",
  description:
    "El código del chat funciona en cualquier sitio web donde se pegue. Agrega tus propios sitios a la lista y el chat solo funcionará ahí, para que nadie pueda usar tu asistente, ni tu plan, con una copia del código.",
  anySite: "Cualquier sitio web",
  sites: { one: "{count} sitio web", other: "{count} sitios web" },
  listLabel: "Sitios web permitidos",
  empty: "Todavía no hay lista: el chat funciona en cualquier sitio web.",
  addFieldLabel: "Dirección del sitio web",
  addHint: "Como en la barra de direcciones del navegador. La dirección con www. y las de http o https cuentan como el mismo sitio.",
  placeholder: "https://trattoria-milano.it",
  add: "Agregar",
  remove: "Quitar {site}",
  invalid: "Esta no es la dirección de un sitio web. Escríbela como en la barra de direcciones del navegador, por ejemplo trattoria-milano.it.",
  duplicate: "Este sitio web ya está en la lista.",
  full: { one: "La lista admite hasta {count} sitio web.", other: "La lista admite hasta {count} sitios web." },
  alwaysAllowed: "Tu página de chat y la vista previa de este panel siempre funcionan.",
  ownerOnly: "Solo un dueño puede cambiar esta lista.",
  save: "Guardar la lista",
  saving: "Guardando…",
  unsaved: "Sin guardar",
  savedToast: "Lista de sitios web guardada",
  clearedToast: "El chat vuelve a funcionar en cualquier sitio web",
};
