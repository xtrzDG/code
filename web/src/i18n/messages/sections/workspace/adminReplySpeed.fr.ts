/** `adminReplySpeed.*` texts of the reply-speed card on the platform admin's client page, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminReplySpeedEn } from "./adminReplySpeed.en";

export const adminReplySpeedFr: Translation<typeof adminReplySpeedEn> = {
  title: "Vitesse de réponse, 7 jours",
  description: "Combien de temps les clients ont attendu, de leur premier message sans réponse à la réponse de l’assistant.",
  median: "Attente typique (médiane)",
  p95: "19 réponses sur 20 en moins de",
  replies: "Réponses mesurées",
  slowNote: "Plus d’une réponse sur vingt a pris plus de 15 secondes. Vérifiez le fournisseur du modèle et les outils de l’établissement.",
  empty: "Aucune réponse mesurée au cours des 7 derniers jours. Les réponses du chat sont mesurées ; les appels et le chat de test ne le sont pas.",
  tableCaption: "Vitesse de réponse par canal",
  channel: "Canal",
  channelReplies: "Réponses",
  channelMedian: "Médiane",
  channelP95: "95 %",
  seconds: "{value} s",
  minutes: "{value} min",
  issueLabel: "Réponses lentes",
  fold: "Médiane {wait}",
};
