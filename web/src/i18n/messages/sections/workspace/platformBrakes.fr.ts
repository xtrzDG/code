/** `platformBrakes.*` texts of the admin System page's platform brakes, payment reconciliation and campaign hold cards, in French. */

import type { Translation } from "../../../translate";
import type { platformBrakesEn } from "./platformBrakes.en";

export const platformBrakesFr: Translation<typeof platformBrakesEn> = {
  brakes: {
    title: "Freins de la plateforme",
    description:
      "La pause arrête tous les assistants d’un coup : les clients lisent, dans leur langue, qu’un collègue prend le relais, et les appels vont au téléphone du personnel de l’établissement. L’arrêt sur budget quotidien fait de même jusqu’à minuit UTC.",
    states: {
      running: "Les assistants répondent",
      paused: "Tous les assistants sont en pause",
      stopped: "Arrêt sur budget quotidien en cours",
    },
    pausedSince: "En pause depuis {time}",
    reason: "Motif :",
    budget:
      "Aujourd’hui, {percent} % du budget quotidien est dépensé ; les assistants s’arrêtent à {stop} %.",
    noBudget:
      "Aucun budget quotidien n’est défini : rien n’arrête les assistants.",
    pause: "Mettre tous les assistants en pause",
    resume: "Relancer tous les assistants",
    pauseTitle: "Mettre tous les assistants en pause ?",
    pauseDescription:
      "L’assistant de chaque établissement cesse immédiatement de répondre. Les clients sont transmis à l’équipe et les appels vont au téléphone du personnel jusqu’à la reprise. Le journal d’audit conserve votre motif.",
    resumeTitle: "Relancer tous les assistants ?",
    resumeDescription:
      "L’assistant de chaque établissement répond de nouveau immédiatement. Le journal d’audit conserve votre motif.",
    paused: "Tous les assistants sont en pause",
    resumed: "Les assistants répondent de nouveau",
  },
  reconciliation: {
    title: "Rapprochement des paiements",
    description:
      "Une fois par jour, les paiements de la dernière semaine sont comparés avec Flitt et Stripe. Un écart n’est jamais corrigé automatiquement : vérifiez-le chez le prestataire.",
    notYet: "Aucun rapprochement n’a encore été effectué aujourd’hui ou hier.",
    summary:
      "Effectué {time} : {checked} paiements comparés, {unreadable} illisibles.",
    allMatch: "Chaque paiement correspond au prestataire",
    differs: "Écarts constatés",
    client: "Établissement",
    provider: "Prestataire",
    recorded: "Ici",
    atProvider: "Chez le prestataire",
    kind: "Écart",
    providers: {
      flitt: "Flitt",
      stripe: "Stripe",
    },
    statuses: {
      created: "Créé",
      processing: "En cours",
      approved: "Payé",
      declined: "Refusé",
      expired: "Expiré",
      reversed: "Remboursé",
    },
    kinds: {
      paid_at_provider: "Payé chez le prestataire, impayé ici",
      failed_at_provider: "Échoué chez le prestataire, payé ici",
      reversed_at_provider: "Remboursé chez le prestataire, payé ici",
      renewal_paid_at_provider:
        "Renouvellement payé chez le prestataire, non enregistré ici",
    },
  },
  campaignHolds: {
    title: "Campagnes suspendues pour vérification",
    description:
      "La campagne de visites de retour d’un client cesse d’écrire quand 5 % ou plus d’au moins 40 clients contactés en 30 jours ont demandé à ne plus recevoir de messages. Convenez d’une audience plus restreinte avec le propriétaire avant de lever la suspension ; ensuite, seuls les messages envoyés depuis comptent.",
    client: "Établissement",
    heldSince: "Suspendue depuis",
    optedOut: "Désinscrits",
    optedOutOf: "{optedOut} sur {sent}",
    release: "Lever la suspension",
    releaseTitle: "Lever la suspension de cette campagne ?",
    releaseDescription:
      "La campagne écrit de nouveau aux clients de l’établissement dès sa prochaine exécution horaire, et les propriétaires sont prévenus. Le journal d’audit du client conserve votre motif.",
    released: "La campagne écrit de nouveau",
  },
};
