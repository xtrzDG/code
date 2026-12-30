/** `privacyRetention.*` texts of Settings → Privacy → "How long data is kept", in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { privacyRetentionEn } from "./privacyRetention.en";

export const privacyRetentionFr: Translation<typeof privacyRetentionEn> = {
  title: "Durée de conservation des données",
  description:
    "Les données des clients sont supprimées automatiquement une fois ces durées écoulées. La politique de confidentialité de votre chat hébergé indique les mêmes durées aux clients.",
  conversations: {
    label: "Conversations des clients",
    hint: "Comptée à partir du dernier message d’une conversation. Ensuite, ses messages, les notes de l’équipe, les transcriptions et les enregistrements d’appels sont supprimés ; les réservations et les demandes ne gardent que ce qui n’est pas personnel.",
  },
  modelRecords: {
    label: "Traces des appels de l’assistant à l’IA",
    hint: "Le texte exact envoyé au modèle d’IA, conservé pour vérifier les réponses. Supprimé ici et dans le journal qualité (Langfuse). 30 jours au maximum.",
  },
  periods: {
    days: { one: "{count} jour", other: "{count} jours" },
    months: { one: "{count} mois", other: "{count} mois" },
    years: { one: "{count} an", other: "{count} ans" },
    recommended: "{period} (recommandé)",
    maximum: "{period} (au maximum)",
  },
  recordings: "Les enregistrements d’appels sont conservés {period}.",
  changeRecordings: "Modifier dans l’onglet Établissement",
  processorsTitle: "Copies chez nos sous-traitants ultérieurs",
  processors: {
    langfuse: "Langfuse : journaux des appels de l’assistant à l’IA",
    elevenlabs: "ElevenLabs : appels téléphoniques (audio et transcription)",
  },
  processorsDeleted: "sont supprimées en même temps que les nôtres, selon ces durées et quand vous effacez les données d’un client :",
  processorsNone:
    "Langfuse et ElevenLabs ne sont pas utilisés sur cette plateforme : ils ne conservent donc aucune copie des données de vos clients.",
  messagingApps:
    "Les discussions sur WhatsApp, Messenger, Instagram et Telegram restent dans l’application du client : ces plateformes ne permettent qu’au client de les supprimer.",
  lastCleanupTitle: "Dernier nettoyage",
  lastCleanup: "{date}",
  nothingDue: "Rien n’était à supprimer.",
  noCleanupYet: "Le premier nettoyage a lieu cette nuit.",
  removed: { one: "{count} élément supprimé", other: "{count} éléments supprimés" },
  counts: {
    deleted_messages: "messages échangés",
    deleted_llm_turns: "traces d’appels à l’IA",
    deleted_notes: "notes de l’équipe",
    deleted_media: "fichiers de clients",
    deleted_missed_calls: "appels manqués",
    erased_calls: "appels",
    anonymized_leads: "demandes",
    anonymized_bookings: "réservations",
    anonymized_handoffs: "transferts à une personne",
  },
  shorterTitle: "Supprimer les données plus anciennes cette nuit ?",
  shorterDescription:
    "Avec des durées plus courtes, le nettoyage de cette nuit supprime définitivement tout ce qui les dépasse (conversations : {conversations} ; traces d’appels à l’IA : {modelRecords}). Cette action est irréversible.",
  shorterConfirm: "Raccourcir et supprimer",
  qualitySampling: {
    label: "Contrôles de qualité des vraies conversations",
    hint: "Chaque nuit, un petit échantillon de conversations terminées (hors chats de test) est noté par le même fournisseur d’IA que celui qui rédige les réponses, pour que les réponses faibles apparaissent dans la qualité de l’assistant. Désactivez-le pour exclure les conversations de vos clients de ces contrôles.",
  },
};
