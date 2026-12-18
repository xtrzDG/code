/** `referrals.*` in Spanish: inviting a business (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { referralsEn } from "./referrals.en";

export const referralsEs: Translation<typeof referralsEn> = {
  title: "Invita a un negocio: un mes gratis",
  lead: "Comparte tu enlace con un negocio que conozcas. Cuando pague su primera factura, los dos reciben un mes gratis de su plan.",
  terms: "El mes llega como crédito en tus próximas facturas. Tus otros negocios propios no cuentan.",
  menu: "Invitar a un negocio",
  menuHint: "Un mes gratis para los dos",
  linkLabel: "Tu enlace de invitación",
  copy: "Copiar enlace",
  share: "Compartir",
  shareText: "Atendemos a nuestros clientes con {app}. Regístrate con mi enlace y los dos recibimos un mes gratis:",
  showQr: "Mostrar código QR",
  hideQr: "Ocultar código QR",
  qrLabel: "Código QR de tu enlace de invitación",
  noLink: "Tu enlace de invitación todavía no está listo. Inténtalo de nuevo más tarde.",
  loading: "Cargando tu invitación…",
  statsLabel: "Tus invitaciones",
  invited: "Registrados",
  paid: "Pagaron",
  rewarded: "Meses ganados",
  close: "Cerrar",
  poweredBy: {
    title: "Enlace “Con la tecnología de”",
    description: "Un pequeño enlace con tu código de invitación debajo del chat, en la página de chat y en la tarjeta impresa.",
    toggle: "Mostrar el enlace “Con la tecnología de”",
    unavailable: "Este ajuste no está disponible para este negocio.",
    hidden: "Desactivado: el chat, la página y la tarjeta no muestran ningún enlace.",
    saved: "Guardado",
    footer: "Con la tecnología de {app}",
  },
  partnerPortal: "Portal de socios",
};
