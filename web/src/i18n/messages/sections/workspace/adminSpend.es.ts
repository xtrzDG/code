/** `adminSpend.*` texts of the platform admin's "Spend today" tile, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminSpendEn } from "./adminSpend.en";

export const adminSpendEs: Translation<typeof adminSpendEn> = {
  title: "Gasto de hoy",
  description: "Lo que la plataforma debe a sus proveedores por el {day} (UTC). Los costos que un proveedor todavía no informó se cuentan a precios previstos.",
  total: "Total de hoy",
  weekMean: "Promedio diario de los 7 días anteriores: {amount}",
  spike: "Muy por encima de lo normal",
  budget: "{percent}% del presupuesto diario de {amount}",
  budgetLabel: "Presupuesto diario usado",
  noBudget: "No hay presupuesto diario configurado (PLATFORM_DAILY_SPEND_BUDGET_USD).",
  providersLabel: "Gasto por proveedor",
  providers: {
    language_model: "Modelo de IA",
    voice: "Agente de voz",
    telephony: "Llamadas",
    whatsapp: "Plantillas de WhatsApp",
    transcription: "Transcripción de notas de voz",
  },
  brakedTitle: "Clientes por encima de un límite de gasto",
  brakedNone: "Hoy ningún cliente superó un límite de gasto.",
  levels: {
    soft_limit: "Modelo más económico",
    hard_limit: "Solo solicitudes",
  },
  brakedLine: "{spend} de {limit}, desde las {time}",
};
