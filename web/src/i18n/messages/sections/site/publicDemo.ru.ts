/** `publicDemo.*` texts of the landing page's live demo chat, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { publicDemoEn } from "./publicDemo.en";

export const publicDemoRu: Translation<typeof publicDemoEn> = {
  label: "Живое демо помощника",
  badge: "Живое демо",
  sampleBadge: "Пример",
  footer: "Демо: ничего не бронируется по-настоящему · не указывайте личные данные",
  pick: "Вид бизнеса",
  place: "{niche} · {city}",
  greeting: "Здравствуйте! Я AI-ассистент {business}. Спросите то, что спросили бы ваши клиенты: цены, часы работы, запись.",
  starters: "Спросите, например",
  genericStarters: {
    hours: "Какие у вас часы работы?",
    prices: "Сколько это стоит?",
    place: "Где вы находитесь?",
  },
  inputLabel: "Ваше сообщение демо-помощнику",
  placeholder: "Напишите так, как написал бы клиент…",
  send: "Отправить",
  typing: "Помощник печатает…",
  restart: "Начать заново",
  you: "Вы",
  assistant: "Помощник",
  outcomes: {
    booking: "Здесь была бы оформлена запись",
    request: "Здесь заявка ушла бы вашему менеджеру",
    handoff: "Здесь разговор перешёл бы к человеку",
  },
  messagesLeft: {
    one: "В этот час осталось {count} сообщение",
    few: "В этот час осталось {count} сообщения",
    many: "В этот час осталось {count} сообщений",
    other: "В этот час осталось {count} сообщения",
  },
  failures: {
    limit: "В демо пришло очень много сообщений. Попробуйте чуть позже или создайте своего помощника — это займёт около десяти минут.",
    unavailable: "Это демо сейчас отдыхает. Попробуйте другой вид бизнеса.",
    offline: "Нет соединения. Проверьте интернет и попробуйте снова.",
    failed: "Сообщение не отправилось. Попробуйте снова.",
  },
  cta: "Создать своего",
};
