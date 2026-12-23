/** `publicPricing.*` texts of prices on the public site, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { publicPricingEn } from "./publicPricing.en";

export const publicPricingFr: Translation<typeof publicPricingEn> = {
  volume: {
    title: "Un autre volume ? Composez votre forfait",
    name: "Volume sur mesure",
    daily: "Une journée type × 30 jours",
    exact: "Volume mensuel",
    direct: "Saisir les totaux mensuels",
    estimate: "Estimer par jour",
    calls: "Appels par jour",
    length: "Minutes par appel",
    chats: "Chats par jour",
    minutes: "Minutes par mois",
    dialogs: "Chats par mois",
    amount: "{price} par mois",
    included: "{minutes} min · {dialogs} chats · {rate} par minute supplémentaire",
    contact: "Nous contacter",
    required: "Saisissez des nombres entiers et au moins une minute ou un chat.",
    large: "Pour ce volume, nous fixerons le prix avec vous.",
    current: "Forfait actuel",
    start: "Créer un compte",
  },
  converted: "{price} par mois dans votre devise",
  billedIn: "Les formules pour ce pays sont facturées en {currency}.",
  conversionNote: "Les montants précédés de ≈ sont indicatifs : convertis depuis l’euro selon {source} au {date} ; vous payez en euros.",
  rateSources: {
    nbg: "le taux officiel de la Banque nationale de Géorgie",
    ecb: "le taux de référence de la Banque centrale européenne",
    official: "les taux officiels des banques centrales",
    planning: "le taux de planification de la plateforme (pas un taux bancaire)",
  },
  setup: {
    title: "Configurez-le vous-même, ou laissez-nous faire",
    subtitle: "Le même assistant dans les deux cas. Vous choisissez au moment de l’abonnement.",
    selfTitle: "Par vous-même",
    selfPrice: "Gratuit",
    selfPoints: {
      guide: "Un guide en huit courtes étapes, avec des réponses déjà rédigées pour votre secteur",
      test: "Un chat de test et des vérifications automatiques avant le lancement",
      channels: "Vous connectez les canaux avec une aide pas à pas",
    },
    doneTitle: "Clés en main",
    donePrice: "{price} une fois",
    donePoints: {
      knowledge: "Nous renseignons vos prix, votre menu et vos règles à partir de votre site ou de vos fichiers",
      channels: "Nous connectons vos canaux et le renvoi d’appel",
      launch: "Nous testons l’assistant avec vous et le lançons ensemble",
    },
  },
  testimonials: {
    title: "Ce qu’en disent les propriétaires",
  },
};
