/** `adminOutreach.*` texts of the platform admin's Outreach page, in Italian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminOutreachEn } from "./adminOutreach.en";

export const adminOutreachIt: Translation<typeof adminOutreachEn> = {
  nav: "Contatti",
  title: "Contatti e visite",
  description:
    "Chi apre il sito dai tuoi link (?ref= e utm_*), chi si registra e chi paga: gli ultimi 30 giorni, orari in UTC. Conteggio senza cookie; gli indirizzi non vengono mai conservati.",
  stripe: {
    live: "Stripe incassa pagamenti reali (modalità live).",
    test: "Stripe è in modalità test: nessun denaro reale viene incassato.",
    not_configured: "Stripe non è configurato.",
  },
  referrals: {
    title: "Visite per codice del link",
    description: "Visite del sito pubblico da link con un codice ref o una campagna, i più visitati prima.",
    empty: "Nessuna visita da un link di campagna negli ultimi 30 giorni.",
    code: "Codice ref",
    noCode: "solo utm",
    last7: "7 giorni",
    last30: "30 giorni",
    lastVisit: "Ultima visita",
    countries: "Paesi",
  },
  visits: {
    title: "Ultime visite",
    description: "Le 50 visite più recenti da link di campagna.",
    empty: "Ancora nessuna visita.",
    time: "Ora",
    page: "Pagina",
    code: "Codice ref",
    campaign: "Fonte / mezzo / campagna",
    from: "Arrivato da",
    country: "Paese",
    browser: "Browser",
  },
  signups: {
    title: "Nuovi titolari",
    description: "Account creati negli ultimi 30 giorni, i più recenti prima, con il link da cui sono arrivati.",
    empty: "Nessun nuovo titolare negli ultimi 30 giorni.",
    date: "Registrazione",
    contact: "E-mail o telefono",
    businesses: "Attività",
    noBusiness: "ancora nessuna",
    code: "Codice ref",
    campaign: "Fonte / campagna",
  },
  payments: {
    title: "Pagamenti",
    description: "Fatture pagate negli ultimi 30 giorni, le più recenti prima.",
    empty: "Nessun pagamento negli ultimi 30 giorni.",
    date: "Pagata",
    business: "Attività",
    amount: "Importo",
    status: "Stato",
    mode: "Modalità",
    modes: {
      live: "reale",
      test: "prova",
      unknown: "—",
    },
    statuses: {
      issued: "emessa",
      paid: "pagata",
      failed: "non riuscita",
      void: "annullata",
    },
  },
};
