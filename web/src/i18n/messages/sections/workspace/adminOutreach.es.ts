/** `adminOutreach.*` texts of the platform admin's Outreach page, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminOutreachEn } from "./adminOutreach.en";

export const adminOutreachEs: Translation<typeof adminOutreachEn> = {
  nav: "Captación",
  title: "Captación",
  description:
    "Quién abre el sitio desde tus enlaces (?ref= y utm_*), quién se registra y quién paga: los últimos 30 días, horas en UTC. Se cuenta sin cookies; las direcciones nunca se guardan.",
  stripe: {
    live: "Stripe cobra pagos reales (modo live).",
    test: "Stripe está en modo de prueba: no se cobra dinero real.",
    not_configured: "Stripe no está configurado.",
  },
  referrals: {
    title: "Visitas por código de enlace",
    description: "Visitas del sitio público desde enlaces con un código ref o una campaña, las más visitadas primero.",
    empty: "Ninguna visita desde un enlace de campaña en los últimos 30 días.",
    code: "Código ref",
    noCode: "solo utm",
    last7: "7 días",
    last30: "30 días",
    lastVisit: "Última visita",
    countries: "Países",
  },
  visits: {
    title: "Últimas visitas",
    description: "Las 50 visitas más recientes desde enlaces de campaña.",
    empty: "Todavía no hay visitas.",
    time: "Hora",
    page: "Página",
    code: "Código ref",
    campaign: "Fuente / medio / campaña",
    from: "Vino de",
    country: "País",
    browser: "Navegador",
  },
  signups: {
    title: "Nuevos propietarios",
    description: "Cuentas creadas en los últimos 30 días, las más recientes primero, con el enlace por el que llegaron.",
    empty: "Ningún propietario nuevo en los últimos 30 días.",
    date: "Registro",
    contact: "Correo o teléfono",
    businesses: "Negocios",
    noBusiness: "aún ninguno",
    code: "Código ref",
    campaign: "Fuente / campaña",
  },
  payments: {
    title: "Pagos",
    description: "Facturas pagadas en los últimos 30 días, las más recientes primero.",
    empty: "Ningún pago en los últimos 30 días.",
    date: "Pagada",
    business: "Negocio",
    amount: "Importe",
    status: "Estado",
    mode: "Modo",
    modes: {
      live: "real",
      test: "prueba",
      unknown: "—",
    },
    statuses: {
      issued: "emitida",
      paid: "pagada",
      failed: "fallida",
      void: "anulada",
    },
  },
};
