/** `adminSpend.*` texts of the platform admin's "Spend today" tile, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminSpendEn } from "./adminSpend.en";

export const adminSpendRu: Translation<typeof adminSpendEn> = {
  title: "Расходы сегодня",
  description: "Сколько платформа должна своим поставщикам за {day} (UTC). Расходы, о которых поставщик ещё не сообщил, считаются по плановым ценам.",
  total: "Всего сегодня",
  weekMean: "Среднее в день за предыдущие 7 дней: {amount}",
  spike: "Намного выше обычного",
  budget: "{percent}% от дневного бюджета {amount}",
  budgetLabel: "Использовано дневного бюджета",
  noBudget: "Дневной бюджет не задан (PLATFORM_DAILY_SPEND_BUDGET_USD).",
  providersLabel: "Расходы по поставщикам",
  providers: {
    language_model: "AI-модель",
    voice: "Голосовой агент",
    telephony: "Телефонные звонки",
    whatsapp: "Шаблоны WhatsApp",
    transcription: "Расшифровка голосовых",
  },
  brakedTitle: "Клиенты сверх лимита расходов",
  brakedNone: "Сегодня ни один клиент не превысил лимит расходов.",
  levels: {
    soft_limit: "Модель подешевле",
    hard_limit: "Только заявки",
  },
  brakedLine: "{spend} из {limit}, с {time}",
};
