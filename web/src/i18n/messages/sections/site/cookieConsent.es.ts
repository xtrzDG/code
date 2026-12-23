/** `cookieConsent.*`: the public site's cookie banner, the way to reopen it from the footer and the cookie statement page (/[locale]/cookies), in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { cookieConsentEn } from "./cookieConsent.en";

export const cookieConsentEs: Translation<typeof cookieConsentEn> = {
  title: "Cookies en este sitio",
  text: "Usamos las cookies que el sitio necesita para funcionar. Con tu consentimiento, también recordamos qué página o enlace te trajo aquí por primera vez, para saber de dónde vienen los negocios que se registran. No usamos cookies publicitarias ni de seguimiento de terceros. Puedes cambiar tu elección en cualquier momento en “Configuración de cookies”, al pie de la página.",
  statementLink: "Leer la declaración de cookies",
  accept: "Aceptar",
  reject: "Rechazar",
  close: "Cerrar y continuar sin aceptar",
  failed: "No se pudo guardar tu elección. Vuelve a intentarlo.",
  settings: "Configuración de cookies",
  nav: "Declaración de cookies",
  description: "Qué cookies usan el sitio y el panel de la plataforma, para qué sirve cada una, cuánto duran y cómo dar o retirar tu consentimiento.",
};
