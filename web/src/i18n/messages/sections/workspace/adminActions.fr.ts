/** `adminActions.*` texts of the admin client page's account actions, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminActionsEn } from "./adminActions.en";

export const adminActionsFr: Translation<typeof adminActionsEn> = {
  menu: "Actions sur le compte",
  reasonLabel: "Motif",
  reasonHint: "Le journal d’audit du client le conserve, avec votre nom.",
  reasonShort: "Indiquez le motif en 8 caractères au moins.",
  done: "Enregistré dans le compte du client",
  autoDebitNote:
    "Ce client paie automatiquement : la carte continue d’être débitée du montant convenu lors du paiement initial. Les remises et avoirs s’appliquent aux factures payées dans l’espace ou par virement bancaire.",
  extend: {
    action: "Prolonger l’essai",
    title: "Prolonger l’essai de {name}",
    description:
      "Un essai en cours se termine plus tard ; un essai terminé sans paiement repart d’aujourd’hui, ses factures sont annulées et le service complet est rétabli.",
    days: "Jours supplémentaires",
    daysHint: "De 1 à 60 jours.",
    daysInvalid: "Saisissez un nombre entier de jours de 1 à 60.",
    confirm: "Prolonger",
  },
  discount: {
    action: "Accorder une remise",
    title: "Une remise pour {name}",
    description:
      "Les périodes qui commencent au plus tard le dernier jour sont facturées avec cette remise sur le prix, hors taxes. Une nouvelle remise remplace la remise en cours.",
    percent: "Remise (%)",
    percentInvalid: "Saisissez un pourcentage entier de 1 à 100.",
    lastDay: "Dernier jour",
    lastDayHint: "Dans le fuseau horaire du client ; trois ans à l’avance au maximum.",
    lastDayInvalid: "Choisissez un jour à partir d’aujourd’hui.",
    confirm: "Accorder la remise",
  },
  credit: {
    action: "Accorder un avoir",
    title: "Avoir pour {name}",
    description:
      "L’avoir est déduit du prix des prochaines factures, hors taxes, jusqu’à épuisement. Une facture annulée restitue son avoir.",
    amount: "Montant, {currency}",
    amountInvalid: "Saisissez un montant supérieur à zéro (deux décimales au maximum).",
    confirm: "Accorder l’avoir",
  },
  waive: {
    action: "Offrir les frais de mise en place",
    title: "Offrir les frais de mise en place de {name} ?",
    description:
      "La facture impayée des frais de mise en place est annulée et ces frais ne sont plus facturés. Des frais déjà payés se remboursent via le prestataire de paiement, pas ici.",
    confirm: "Offrir les frais",
  },
  payment: {
    action: "Enregistrer un paiement",
    title: "Enregistrer un paiement de {name}",
    description:
      "Un règlement reçu en dehors du paiement par carte solde immédiatement une facture ouverte. Une période payée rétablit le service complet, comme le ferait un paiement par carte.",
    invoice: "Facture",
    noOpenInvoices: "Le client n’a aucune facture ouverte.",
    method: "Mode de règlement",
    methods: {
      bank_transfer: "Virement bancaire",
      cash: "Espèces",
    },
    reference: "Référence",
    referenceHint: "La référence du relevé bancaire ou le numéro du reçu d’espèces.",
    referenceInvalid: "Saisissez la référence (120 caractères au maximum).",
    confirm: "Marquer comme payée",
  },
  plan: {
    action: "Changer de formule",
    title: "Changer la formule de {name}",
    description:
      "La prochaine facture applique le prix du barème, sans passer par le paiement en ligne. Si le montant débité change, les paiements automatiques s’arrêtent et les factures impayées à l’ancien prix sont annulées ; une formule sans voix désactive l’agent vocal.",
    plan: "Formule",
    period: "Facturation",
    confirm: "Changer de formule",
  },
  account: {
    title: "Accordé au client",
    description: "Ce que l’équipe de la plateforme a accordé à ce compte : l’essai, une remise, un avoir et les frais de mise en place.",
    trialEnds: "Fin de l’essai",
    noTrial: "Aucun essai en cours",
    discount: "Remise",
    discountActive: "{percent} sur les périodes commençant jusqu’au {date}",
    discountEnded: "{percent}, terminée le {date}",
    noDiscount: "Aucune",
    credit: "Avoir restant",
    setupFee: "Frais de mise en place",
    setupFeeWaived: "Offerts",
    setupFeeCharged: "Facturés le cas échéant",
    noSubscription: "Le client n’a pas encore d’abonnement : les actions sur le compte en attendent un.",
  },
  onboarding: {
    title: "Mise en place clés en main demandée",
    description: "Le {date}, le propriétaire a demandé à l’équipe de la plateforme de configurer l’établissement ({plan}).",
    markDone: "Marquer comme faite",
    marked: "La mise en place clés en main est marquée comme faite",
  },
};
