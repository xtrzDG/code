/** `adminOutreach.*` texts of the platform admin's Outreach page, in French (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminOutreachEn } from "./adminOutreach.en";

export const adminOutreachFr: Translation<typeof adminOutreachEn> = {
  nav: "Prospection",
  title: "Prospection",
  description:
    "Qui ouvre le site depuis vos liens (?ref= et utm_*), qui s'inscrit et qui paie : les 30 derniers jours, heures en UTC. Compté sans cookies ; les adresses ne sont jamais conservées.",
  stripe: {
    live: "Stripe encaisse de vrais paiements (mode live).",
    test: "Stripe est en mode test : aucun argent réel n'est encaissé.",
    not_configured: "Stripe n'est pas configuré.",
  },
  referrals: {
    title: "Visites par code de lien",
    description: "Visites du site public par des liens avec un code ref ou une campagne, les plus visités d'abord.",
    empty: "Aucune visite depuis un lien de campagne ces 30 derniers jours.",
    code: "Code ref",
    noCode: "utm seulement",
    last7: "7 jours",
    last30: "30 jours",
    lastVisit: "Dernière visite",
    countries: "Pays",
  },
  visits: {
    title: "Dernières visites",
    description: "Les 50 visites les plus récentes depuis des liens de campagne.",
    empty: "Aucune visite pour l'instant.",
    time: "Heure",
    page: "Page visitée",
    code: "Code ref",
    campaign: "Source / support / campagne",
    from: "Venu de",
    country: "Pays",
    browser: "Navigateur",
  },
  signups: {
    title: "Nouveaux propriétaires",
    description: "Comptes créés ces 30 derniers jours, les plus récents d'abord, avec le lien par lequel ils sont venus.",
    empty: "Aucun nouveau propriétaire ces 30 derniers jours.",
    date: "Inscription",
    contact: "E-mail ou téléphone",
    businesses: "Entreprises",
    noBusiness: "aucune pour l'instant",
    code: "Code ref",
    campaign: "Source / campagne",
  },
  payments: {
    title: "Paiements",
    description: "Factures payées ces 30 derniers jours, les plus récentes d'abord.",
    empty: "Aucun paiement ces 30 derniers jours.",
    date: "Payée",
    business: "Entreprise",
    amount: "Montant",
    status: "Statut",
    mode: "Mode de paiement",
    modes: {
      live: "réel",
      test: "essai",
      unknown: "—",
    },
    statuses: {
      issued: "émise",
      paid: "payée",
      failed: "échouée",
      void: "annulée",
    },
  },
};
