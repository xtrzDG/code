/** `topics.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { topicsEn } from "./topics.en";

export const topicsFr: Translation<typeof topicsEn> = {
  title: "Ce que demandent les clients",
  description: "Les premiers messages des 30 derniers jours, regroupés par sujet chaque nuit.",
  updated: "Regroupés le {date}",
  waiting: "Les sujets apparaissent après la première nuit avec des conversations.",
  empty: "Aucun client n’a encore écrit au cours des 30 derniers jours.",
  conversations: { one: "{count} conversation", other: "{count} conversations" },
  unanswered: { one: "{count} sans réponse", other: "{count} sans réponse" },
  unansweredHint: "Les questions auxquelles l’assistant n’a pas su répondre : ajoutez une réponse et il y parviendra.",
  addAnswer: "Ajouter une réponse",
  otherLanguages: "Autres langues",
  otherTopic: "Autres questions",
  languageLabel: "Langue",
  loading: "Chargement des sujets…",
};
