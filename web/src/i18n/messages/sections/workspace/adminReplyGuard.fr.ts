/** `adminReplyGuard.*` texts of the reply-guard card on the platform admin's client page, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminReplyGuardEn } from "./adminReplyGuard.en";

export const adminReplyGuardFr: Translation<typeof adminReplyGuardEn> = {
  title: "Filtre des réponses, 7 jours",
  description:
    "Les réponses retenues par le filtre parce que des chiffres, affirmations ou coordonnées ne figuraient pas dans les données de l’établissement, et les messages qui ont tenté de modifier les instructions de l’assistant.",
  checked: "Réponses contrôlées",
  heldBack: "Retenues",
  heldBackShare: "{share} des réponses",
  rewritten: "Réécrites une fois",
  handedOff: "Transmises au personnel",
  injectionFlags: "Tentatives d’injection",
  heldBackNote:
    "Le filtre a retenu au moins une réponse sur six. Vérifiez les informations et les prix de l’établissement : il manque à l’assistant quelque chose que les clients demandent.",
  probedNote:
    "Quelqu’un tente sans cesse de modifier les instructions de l’assistant. Les contacts sont bloqués pendant une journée après trois tentatives ; consultez les conversations.",
  empty: "Aucune réponse contrôlée ces 7 derniers jours.",
  issueLabel: "Pic du filtre des réponses",
  /** The card folded into a row on a phone. */
  fold: "{share} retenues",
};
