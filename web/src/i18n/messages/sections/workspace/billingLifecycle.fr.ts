/** `billingLifecycle.*` texts of Settings → Billing (why owners cancel, the offers instead, the seasonal pause), in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { billingLifecycleEn } from "./billingLifecycle.en";

export const billingLifecycleFr: Translation<typeof billingLifecycleEn> = {
  reasons: {
    too_expensive: "C’est trop cher",
    seasonal_break: "Nous sommes fermés pour la saison",
    not_enough_use: "Trop peu de clients écrivent ou appellent en ce moment",
    missing_feature: "Il manque une fonction dont nous avons besoin",
    answer_quality: "Les réponses ne sont pas assez bonnes",
    switched_provider: "Nous passons à un autre service",
    closing_business: "Nous fermons l’établissement",
    somethingElse: "Autre chose",
  },
  cancel: {
    reasonLegend: "Quelle est la raison principale ?",
    reasonHint: "Cela nous aide à nous améliorer, et il existe peut-être une solution qui vous convient mieux qu’une résiliation.",
    detailsLabel: "Quelque chose à ajouter ?",
    detailsPlaceholder: "En quelques mots",
    continue: "Continuer",
    offerTitle: "Avant de partir",
    cancelAnyway: "Non, résilier quand même",
    back: "Retour",
  },
  offerKinds: {
    pause: "Pause saisonnière",
    downgrade: "Formule moins chère",
    credit: "Avoir unique",
  },
  offers: {
    pause: {
      title: "Faites plutôt une pause saisonnière",
      description:
        "Un mois en pause coûte {price} : l’assistant continue de prendre les demandes, vos canaux restent connectés et le service complet revient de lui-même.",
      confirm: { one: "Mettre en pause {count} mois", other: "Mettre en pause {count} mois" },
    },
    downgrade: {
      title: "Gardez votre assistant pour moins cher",
      description:
        "« {plan} » coûte {price}. Vos réponses, canaux et paramètres restent tels quels ; le nouveau prix s’applique à partir de la prochaine facture.",
      confirm: "Passer à « {plan} »",
    },
    credit: {
      title: "Restez, et nous vous offrons {amount}",
      description: "Nous créditons {amount} sur votre compte ; ce montant est déduit de votre prochaine facture.",
      confirm: "Accepter l’avoir",
    },
    taken: {
      pause: "La pause est programmée",
      downgrade: "La formule a été changée",
      credit: "L’avoir est sur votre compte",
    },
  },
  pause: {
    title: "Pause saisonnière",
    description:
      "Fermé pour la saison ? Faites une pause au lieu de résilier : l’assistant continue de prendre les demandes, vos canaux restent connectés et le service complet revient de lui-même.",
    price: "{price} par mois, soit {percent} % du prix de votre formule",
    monthsLegend: "Durée",
    months: { one: "{count} mois", other: "{count} mois" },
    window: "Du {start} au {until}",
    submit: "Mettre en pause à partir du {date}",
    allowance: "Pause déjà utilisée : {months} ({window}).",
    allowanceMonths: { one: "{used} mois sur {cap}", other: "{used} mois sur {cap}" },
    allowanceWindow: { one: "dernier mois", other: "{window} derniers mois" },
    scheduledTitle: "Pause programmée",
    scheduled:
      "Du {start} au {until}, l’assistant ne prend que les demandes. Les paiements automatiques sont suspendus ; les paiements au plein tarif reprennent après la pause.",
    callOff: "Annuler la pause",
    calledOff: "La pause est annulée",
    pausedTitle: "En pause jusqu’au {date}",
    paused:
      "L’assistant ne prend que les demandes ; vos canaux restent connectés. Chaque mois de pause est facturé {percent} % du prix de votre formule.",
    resume: "Reprendre le service complet",
    resumeTitle: "Reprendre le service complet maintenant ?",
    resumeDescription:
      "L’assistant répond de nouveau aux clients et prend les réservations. Si ce mois de pause est déjà payé, le service complet revient à sa fin ; sinon immédiatement, et la période suivante est due.",
    resumed: "Le service complet revient",
    plansHint: "Pendant la pause, la formule reste inchangée ; reprenez le service complet pour la modifier.",
    unavailable: {
      not_active: "Une pause n’est possible qu’avec un abonnement mensuel payé.",
      not_monthly: "Une formule annuelle ne peut pas être mise en pause.",
      allowance_used: "Quatre mois de pause ont été utilisés sur les douze derniers ; vous pourrez refaire une pause plus tard.",
    },
  },
  facts: {
    pause: "Pause saisonnière",
  },
  errors: {
    offerGone: "Cette offre n’est plus disponible. Fermez la fenêtre et réessayez.",
    pauseGone: "Une pause n’est pas possible pour le moment. Rechargez la page pour savoir pourquoi.",
  },
};
