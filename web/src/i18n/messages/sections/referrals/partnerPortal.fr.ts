/** `partnerPortal.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { partnerPortalEn } from "./partnerPortal.en";

export const partnerPortalFr: Translation<typeof partnerPortalEn> = {
  title: "Espace partenaire",
  description: "Vos liens, les établissements qu’ils ont apportés et ce que vous avez gagné.",
  rate: "Votre commission : {rate} de chaque facture payée par ces établissements, hors taxes.",
  paused: "Votre partenariat est en pause : les nouveaux paiements ne génèrent aucune commission tant que l’équipe de la plateforme ne l’a pas réactivé.",
  legal: "Votre contrat et les modalités de versement sont convenus avec l’équipe de la plateforme.",
  links: {
    title: "Vos liens",
    description: "Créez un lien pour chaque endroit où vous le partagez : le libellé indique d’où viennent les inscriptions.",
    none: "Vous n’avez pas encore de codes : l’équipe de la plateforme les ajoute.",
    source: "Où vous le partagez",
    sourcePlaceholder: "Instagram",
    sourceHint: "Facultatif. Lettres latines, chiffres, points, tirets et tirets bas.",
    sourceInvalid: "Utilisez uniquement des lettres latines, des chiffres, des points, des tirets et des tirets bas.",
    code: "Code partenaire",
    qrLabel: "Code QR du lien avec {code}",
    showQr: "Code QR",
    hideQr: "Masquer le code QR",
  },
  totals: {
    title: "Vos commissions",
    businesses: "Établissements apportés",
    paying: "Ont déjà payé",
    accrued: "À verser",
    paid: "Versé",
  },
  businesses: {
    title: "Les établissements que vous avez apportés",
    empty: "Aucun établissement pour l’instant. Partagez votre lien pour apporter le premier.",
    signedUp: "Inscription",
    firstPaid: "Premier paiement",
    notYet: "Pas encore",
    unnamed: "Établissement",
  },
  commissions: {
    title: "Commission par facture",
    empty: "Aucune commission pour l’instant : elles apparaissent quand un établissement que vous avez apporté paie.",
    base: "Facture hors taxes",
    status: "Statut",
    statuses: {
      accrued: "À verser",
      paid: "Versée",
    },
  },
  showMore: "Afficher plus",
  loading: "Chargement…",
};
