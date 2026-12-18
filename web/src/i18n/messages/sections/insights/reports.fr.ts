/** `reports.*` in French: Overview → Reports (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { reportsEn } from "./reports.en";

export const reportsFr: Translation<typeof reportsEn> = {
  description: "Ce que l’assistant a fait chaque mois et chaque semaine, et les résumés que vous recevez à ce sujet.",
  loading: "Chargement des rapports…",
  opened: "Depuis votre résumé",
  past: "Rapports précédents",
  kindLabel: "Type de rapport",
  kinds: {
    monthly: "Mensuel",
    weekly: "Hebdomadaire",
    daily: "Quotidien",
  },
  empty: {
    title: "Aucun rapport pour l’instant",
    monthly: "Le premier rapport mensuel est établi le 1er du mois, sur le mois précédent.",
    weekly: "Les résumés hebdomadaires sont établis le lundi, sur la semaine précédente.",
    daily: "Les résumés quotidiens sont établis chaque matin pour les propriétaires qui les ont activés.",
  },
  monthSoFar: {
    title: "Ce mois-ci jusqu’à présent",
    next: "Le rapport complet arrive le {date}",
  },
  summary: {
    bookings: { one: "{count} réservation", other: "{count} réservations" },
    requests: { one: "{count} demande", other: "{count} demandes" },
  },
  delivery: {
    sent: { one: "Envoyé à {count} propriétaire", other: "Envoyé à {count} propriétaires" },
    quiet: "Non envoyé : période calme",
    noRecipients: "Personne ne l’avait activé",
  },
  details: {
    toggle: "Tous les chiffres",
    caption: "Les chiffres du rapport comparés à la période précédente",
    measure: "Indicateur",
    change: "Évolution",
    before: "avant : {value}",
    noCheck: "Aucun panier moyen n’était défini : le rapport ne contient donc pas d’estimation en argent.",
    ownerCheck: "Montants estimés avec votre panier moyen de {money}.",
    typicalCheck: "Montants estimés avec le panier moyen habituel de {money} pour votre type d’établissement.",
    bookedPrices: "Montants calculés à partir des prix de ce qui a été réservé.",
    mixedCheck: "Montants calculés à partir des prix de ce qui a été réservé ; les réservations sans prix comptent pour le panier moyen de {money}.",
  },
  rows: {
    assistantBookings: "Réservations de l’assistant",
    estimate: "Valeur (estimation)",
    staffTime: "Temps de personnel économisé",
    afterHours: "Conversations hors horaires",
    conversations: "Conversations",
    customerMessages: "Messages des clients",
    assistantReplies: "Réponses de l’assistant",
    calls: "Appels pris",
    bookings: "Toutes les réservations",
    requests: "Demandes",
    handoffs: "Transmises à une personne",
  },
  duration: {
    hoursMinutes: "{hours} h {minutes}",
    minutes: "{minutes} min",
  },
  digests: {
    title: "Vos résumés",
    description: "Ce que l’assistant a fait, envoyé dans votre langue avec un lien pour revenir ici.",
    monthly: "Rapport mensuel",
    monthlyHint: "Le 1er du mois à 9 h, sur le mois précédent",
    weekly: "Résumé hebdomadaire",
    weeklyHint: "Le lundi à 9 h, sur la semaine précédente",
    daily: "Résumé quotidien",
    dailyHint: "Chaque matin à 9 h, sur la veille",
  },
};
