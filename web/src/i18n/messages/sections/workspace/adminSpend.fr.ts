/** `adminSpend.*` texts of the platform admin's "Spend today" tile, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminSpendEn } from "./adminSpend.en";

export const adminSpendFr: Translation<typeof adminSpendEn> = {
  title: "Dépenses du jour",
  description: "Ce que la plateforme doit à ses fournisseurs pour le {day} (UTC). Les coûts qu’un fournisseur n’a pas encore déclarés sont comptés aux prix prévus.",
  total: "Total du jour",
  weekMean: "Moyenne quotidienne des 7 jours précédents : {amount}",
  spike: "Bien au-dessus de l’habitude",
  budget: "{percent} % du budget quotidien de {amount}",
  budgetLabel: "Budget quotidien utilisé",
  noBudget: "Aucun budget quotidien n’est défini (PLATFORM_DAILY_SPEND_BUDGET_USD).",
  providersLabel: "Dépenses par fournisseur",
  providers: {
    language_model: "Modèle d’IA",
    voice: "Agent vocal",
    telephony: "Appels téléphoniques",
    whatsapp: "Modèles WhatsApp",
    transcription: "Transcription des messages vocaux",
  },
  brakedTitle: "Clients ayant dépassé une limite de dépenses",
  brakedNone: "Aucun client n’a dépassé de limite de dépenses aujourd’hui.",
  levels: {
    soft_limit: "Modèle moins coûteux",
    hard_limit: "Demandes uniquement",
  },
  brakedLine: "{spend} sur {limit}, depuis {time}",
};
