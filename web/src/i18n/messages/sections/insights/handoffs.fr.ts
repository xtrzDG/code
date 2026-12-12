/** `handoffs.*` in French: conversations that need a person (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { handoffsEn } from "./handoffs.en";

export const handoffsFr: Translation<typeof handoffsEn> = {
  urgency: {
    critical: "Critique",
    high: "Urgente",
    normal: "Normale",
    low: "Faible",
  },
  reason: {
    customer_request: "A demandé une personne",
    complaint: "Réclamation",
    vip_guest: "Client VIP",
    non_standard_request: "Demande inhabituelle",
    unknown_answer: "L’assistant ne connaissait pas la réponse",
    emergency: "Urgence",
    sensitive_topic: "Sujet sensible",
    profile_rule: "Une de vos règles",
    unverified_numbers: "Prix ou chiffres non confirmés",
  },
  status: {
    pending: "Notification en cours",
    notified: "Personnel prévenu",
    notification_failed: "Échec de la notification",
    resolved: "Résolu",
  },
  notificationFailedHint: "Le personnel n’a pas reçu la notification. Rappelez le client et vérifiez les contacts dans les paramètres.",
  summaryCodes: {
    model_declined: "L’assistant n’a pas voulu répondre à ce message.",
    model_unavailable: "L’assistant a été brièvement indisponible et n’a pas pu répondre.",
    answer_unfinished: "L’assistant n’a pas pu terminer sa réponse.",
    unverified_values: "L’assistant n’a pas envoyé une réponse contenant des chiffres ou des affirmations absents des informations de votre établissement.",
    call_booking_unverified_values:
      "Pendant l’appel, l’assistant a cité des chiffres absents des informations de votre établissement. Comparez la réservation issue de cet appel avec la transcription.",
    call_request_unverified_values:
      "Pendant l’appel, l’assistant a cité des chiffres absents des informations de votre établissement. Comparez la demande issue de cet appel avec la transcription.",
    reply_undelivered: "La réponse de l’assistant n’est pas parvenue au client. Contactez-le par un autre moyen.",
    data_erased: "Données effacées à la demande du client.",
  },
  summaryCodesWithValues: {
    unverified_values:
      "L’assistant n’a pas envoyé une réponse contenant des chiffres ou des affirmations absents des informations de votre établissement ({values}).",
    call_booking_unverified_values:
      "Pendant l’appel, l’assistant a cité des chiffres absents des informations de votre établissement ({values}). Comparez la réservation issue de cet appel avec la transcription.",
    call_request_unverified_values:
      "Pendant l’appel, l’assistant a cité des chiffres absents des informations de votre établissement ({values}). Comparez la demande issue de cet appel avec la transcription.",
  },
  quote: {
    customer: "Le message du client",
    reply: "La réponse qui n’est pas arrivée",
  },
};
