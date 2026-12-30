/** `billingCard.*` texts of Settings → Billing (the card on file, payment retries, the trial's "Save card" prompt), in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { billingCardEn } from "./billingCard.en";

export const billingCardFr: Translation<typeof billingCardEn> = {
  title: "Carte de paiement",
  description: "Les paiements automatiques de l’abonnement sont débités sur cette carte.",
  endingIn: "Carte se terminant par {digits}",
  expires: "Expire le {date}",
  noExpiry: "Date d’expiration non communiquée",
  expiryStates: {
    expired: "Expirée",
    expiring: "Expire bientôt",
  },
  facts: {
    provider: "Service de paiement",
    savedAt: "Enregistrée le",
  },
  noCard: "Aucune carte enregistrée pour l’instant",
  noCardTrial: "Enregistrez une carte et l’abonnement se poursuivra de lui-même à la fin de l’essai.",
  noCardPaid: "Enregistrez une carte pour que les prochains paiements se fassent d’eux-mêmes.",
  cardWithoutDetails: "Une carte est enregistrée chez {provider}. Ses détails s’afficheront ici après le prochain paiement.",
  expiredHint: "Cette carte a expiré. Utilisez une nouvelle carte pour le prochain paiement.",
  expiringHint: "Cette carte expire bientôt. Utilisez une nouvelle carte pour que le prochain paiement aboutisse.",
  noCharge: "Enregistrer une carte ne débite rien : le service de paiement la vérifie seulement.",
  payToSave: "Payer la facture en attente enregistre la carte avec laquelle vous payez.",
  setupFeeNow: "L’enregistrement de la carte débite dès maintenant les frais uniques de mise en place de {amount}. Les paiements mensuels commencent à la fin de l’essai.",
  retryUsesNewCard: "La prochaine tentative débitera la carte que vous enregistrez.",
  save: "Enregistrer la carte",
  update: "Changer de carte",
  opening: "Ouverture…",
  retry: {
    title: "Le paiement automatique n’a pas abouti",
    declined: "La carte a été refusée. Nous réessaierons automatiquement.",
    outcomes: {
      claimed: "Tentative {attempt} sur {total} en cours.",
      approved: "La tentative {attempt} sur {total} a abouti. Le paiement est en cours de confirmation.",
      declined: "La tentative {attempt} sur {total} a été refusée.",
      processing: "La tentative {attempt} sur {total} est en cours de traitement.",
      failed: "La tentative {attempt} sur {total} n’a pas atteint le service de paiement.",
      not_possible: "La tentative {attempt} sur {total} n’a pas été possible : aucune carte enregistrée à débiter.",
      skipped: "La tentative {attempt} sur {total} a été ignorée.",
    },
    next: "Prochaine tentative : {date}",
    noMore: "Plus aucune tentative. À partir du {date}, l’assistant se limite à prendre les demandes.",
  },
  trialPrompt: {
    title: { one: "Il reste {count} jour d’essai", other: "Il reste {count} jours d’essai" },
    body: "Rien n’est débité avant le {date} : enregistrez une carte maintenant et l’assistant continuera de répondre après l’essai.",
    bodyWithSetupFee: "Enregistrez une carte maintenant : elle règle les frais uniques de mise en place de {amount}, et, à partir du {date}, les paiements mensuels y seront débités. L’assistant continuera de répondre après l’essai.",
  },
  returned: {
    title: "Enregistrement de votre carte",
    pending: "La carte s’affichera ici dès que le service de paiement l’aura confirmée, généralement en moins d’une minute.",
    savedTitle: "Carte enregistrée",
    saved: "Les paiements automatiques sont désormais débités sur cette carte.",
  },
  errors: {
    cannotSave: "Impossible d’enregistrer une carte pour le moment. Payez plutôt la facture en attente : cela enregistre la carte avec laquelle vous payez.",
  },
};
