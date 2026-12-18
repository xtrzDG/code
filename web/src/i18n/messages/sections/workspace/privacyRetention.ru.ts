/** `privacyRetention.*` texts of Settings → Privacy → "How long data is kept", in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { privacyRetentionEn } from "./privacyRetention.en";

export const privacyRetentionRu: Translation<typeof privacyRetentionEn> = {
  title: "Сколько хранятся данные",
  description:
    "Данные клиентов удаляются автоматически по истечении этих сроков. В политике конфиденциальности вашей страницы чата клиентам указаны те же сроки.",
  conversations: {
    label: "Разговоры",
    hint: "Считается от последнего сообщения разговора. Затем удаляются его сообщения, заметки команды, расшифровки и аудиозаписи звонков; в записях, заявках и обращениях остаётся только то, что не относится к персональным данным.",
  },
  modelRecords: {
    label: "Записи AI-запросов помощника",
    hint: "Точный текст, отправленный AI-модели, хранится для проверки ответов. Удаляется здесь и в журнале качества (Langfuse). Не дольше 30 дней.",
  },
  periods: {
    days: { one: "{count} день", few: "{count} дня", many: "{count} дней", other: "{count} дня" },
    months: { one: "{count} месяц", few: "{count} месяца", many: "{count} месяцев", other: "{count} месяца" },
    years: { one: "{count} год", few: "{count} года", many: "{count} лет", other: "{count} года" },
    recommended: "{period} (рекомендуется)",
    maximum: "{period} (максимум)",
  },
  recordings: "Аудиозаписи звонков хранятся {period}.",
  changeRecordings: "Изменить в разделе «Бизнес»",
  processorsTitle: "Копии у наших субобработчиков",
  processors: {
    langfuse: "Langfuse: журналы AI-запросов помощника",
    elevenlabs: "ElevenLabs: телефонные звонки (аудио и расшифровка)",
  },
  processorsDeleted: "удаляются вместе с нашими — по этим срокам и когда вы удаляете данные клиента:",
  processorsNone:
    "Langfuse и ElevenLabs на этой платформе не используются, поэтому копий данных ваших клиентов у них нет.",
  messagingApps:
    "Переписка в WhatsApp, Messenger, Instagram и Telegram остаётся в приложении клиента: эти платформы позволяют удалить её только самому клиенту.",
  lastCleanupTitle: "Последняя очистка",
  lastCleanup: "{date}",
  nothingDue: "Удалять было нечего.",
  noCleanupYet: "Первая очистка пройдёт сегодня ночью.",
  removed: {
    one: "Удалено записей: {count}",
    few: "Удалено записей: {count}",
    many: "Удалено записей: {count}",
    other: "Удалено записей: {count}",
  },
  counts: {
    deleted_messages: "сообщения",
    deleted_llm_turns: "записи AI-запросов",
    deleted_notes: "заметки команды",
    deleted_media: "файлы клиентов",
    deleted_missed_calls: "пропущенные звонки",
    erased_calls: "звонки",
    anonymized_leads: "заявки",
    anonymized_bookings: "записи",
    anonymized_handoffs: "передачи человеку",
  },
  shorterTitle: "Удалить старые данные сегодня ночью?",
  shorterDescription:
    "С более короткими сроками ночная очистка навсегда удалит всё, что за них выходит (разговоры: {conversations}; записи AI-запросов: {modelRecords}). Это нельзя отменить.",
  shorterConfirm: "Сократить и удалить",
  qualitySampling: {
    label: "Проверка качества настоящих разговоров",
    hint: "Каждую ночь небольшую выборку завершённых разговоров (кроме тестовых чатов) оценивает тот же AI-провайдер, который пишет ответы, — так слабые ответы видны в разделе качества помощника. Выключите, чтобы разговоры ваших клиентов не попадали в эти проверки.",
  },
};
