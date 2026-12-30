/** `partnerPortal.*` in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { partnerPortalEn } from "./partnerPortal.en";

export const partnerPortalEs: Translation<typeof partnerPortalEn> = {
  title: "Portal de socios",
  description: "Tus enlaces, los negocios que trajeron y lo que ganaste.",
  rate: "Tu comisión: {rate} de cada factura que pagan esos negocios, antes de impuestos.",
  paused: "Tu colaboración está en pausa: los pagos nuevos no generan comisión hasta que el equipo de la plataforma la reactive.",
  legal: "Tu contrato y la forma en que recibes los pagos se acuerdan con el equipo de la plataforma.",
  links: {
    title: "Tus enlaces",
    description: "Crea un enlace para cada lugar donde lo compartes: la etiqueta muestra de dónde vienen los registros.",
    none: "Todavía no tienes códigos: los agrega el equipo de la plataforma.",
    source: "Dónde lo compartes",
    sourcePlaceholder: "Instagram",
    sourceHint: "Opcional. Letras latinas, dígitos, puntos, guiones y guiones bajos.",
    sourceInvalid: "Usa solo letras latinas, dígitos, puntos, guiones y guiones bajos.",
    code: "Código",
    qrLabel: "Código QR del enlace con {code}",
    showQr: "Código QR",
    hideQr: "Ocultar el código QR",
  },
  totals: {
    title: "Comisiones",
    businesses: "Negocios traídos",
    paying: "Ya pagaron",
    accrued: "Por pagar",
    paid: "Pagado",
  },
  businesses: {
    title: "Negocios que trajiste",
    empty: "Todavía no hay negocios. Comparte tu enlace para traer el primero.",
    signedUp: "Registro",
    firstPaid: "Primer pago",
    notYet: "Todavía no",
    unnamed: "Negocio",
  },
  commissions: {
    title: "Comisión por factura",
    empty: "Todavía no hay comisiones: aparecen cuando paga un negocio que trajiste.",
    base: "Factura antes de impuestos",
    status: "Estado",
    statuses: {
      accrued: "Por pagar",
      paid: "Pagada",
    },
  },
  showMore: "Mostrar más",
  loading: "Cargando…",
};
