/** `roi.*` texts of the landing page's value calculator, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { roiEn } from "./roi.en";

export const roiFr: Translation<typeof roiEn> = {
  title: "Combien vous coûtent les demandes manquées ?",
  subtitle: "Ne comptez que ce qui arrive quand personne ne peut répondre. Le reste est un simple calcul, avec vos chiffres.",
  niche: "Votre type d’établissement",
  missed: "Appels et messages manqués ou traités trop tard, par mois",
  missedHint: "Un appel auquel personne n’a répondu, un message traité des heures plus tard",
  afterHours: "Dont en dehors des heures d’ouverture",
  check: "Panier moyen",
  checkHint: "Un panier habituel pour ce type d’établissement ; remplacez-le par le vôtre",
  checkUnknown: "Le panier varie beaucoup ici : saisissez le vôtre",
  conversion: "Demandes qui deviennent une réservation",
  plan: "Comparer avec la formule",
  percent: "{value} %",
  resultLabel: "L’assistant vous apporterait environ",
  bookings: {
    one: "{count} réservation de plus par mois",
    other: "{count} réservations de plus par mois",
  },
  bookingsUnderOne: "moins d’une réservation de plus par mois",
  perMonth: "{value} par mois",
  multiple: "{multiple}× le prix de {plan} ({price} par mois)",
  belowPrice: "Moins que le prix de {plan} ({price} par mois) : comptez aussi le temps que votre équipe gagne sur les réponses.",
  breakEven: {
    one: "{count} réservation par mois rembourse la formule",
    other: "{count} réservations par mois remboursent la formule",
  },
  noCheck: "Saisissez un panier moyen pour voir le montant.",
  breakdown: {
    label: "Le détail du calcul",
    answered: "Réponses en dehors des heures d’ouverture",
    bookings: "Dont réservations",
    check: "Panier moyen",
  },
  note: "Une estimation à partir de vos chiffres, pas une promesse. Dans votre espace, vous voyez les chiffres réels : demandes traitées, réservations et ce qu’elles ont rapporté.",
  currency: "en {currency}",
};
