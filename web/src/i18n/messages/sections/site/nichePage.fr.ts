/** `nichePage.*` texts of the public page for one kind of business, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { nichePageEn } from "./nichePage.en";

export const nichePageFr: Translation<typeof nichePageEn> = {
  metaTitle: "{niche} : un assistant IA pour les appels et les messages",
  metaDescription: "{description} L’assistant répond jour et nuit dans la langue de vos clients, prend les réservations et les demandes et transmet les cas complexes à votre équipe.",
  breadcrumb: "Secteurs d’activité",
  eyebrow: "Un assistant IA pour ce secteur",
  title: "{niche} : une réponse à chaque appel et à chaque message",
  lead: "L’assistant sait ce que demandent habituellement les clients de ce secteur, répond à partir de vos propres prix et règles et n’invente jamais rien.",
  primary: "Créer un assistant",
  secondary: "Essayer la démo",
  doesTitle: "Ce que fait l’assistant ici",
  books: "Réserve : {resource}, selon vos horaires et les places libres",
  noBookings: "Prend les commandes et les demandes avec les détails dont votre équipe a besoin",
  answers: "Répond aux questions sur les prix, les horaires et les règles dans la langue du client",
  handoff: "Transmet les réclamations et les demandes inhabituelles à une personne avec un court résumé",
  sensitive: "Les questions sensibles (santé, sécurité, juridique) vont toujours à une personne : l’assistant ne donne pas de conseils à ce sujet",
  integrationsTitle: "Fonctionne avec",
  plansTitle: "Les formules adaptées",
  plansText: "Les établissements de ce type commencent généralement avec {plans}. Chaque formule comprend un essai gratuit.",
  pricingLink: "Voir les prix",
  demoTitle: "Parlez à un assistant de démonstration",
  demoText: "Un établissement de démonstration de ce secteur répond comme un vrai ; rien n’est réellement réservé.",
  otherTitle: "Autres secteurs d’activité",
  notFound: "Ce secteur d’activité n’existe pas.",
};
