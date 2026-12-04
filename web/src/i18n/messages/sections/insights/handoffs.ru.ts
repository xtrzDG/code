/** `handoffs.*` in Russian: conversations that need a person (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { handoffsEn } from "./handoffs.en";

export const handoffsRu: Translation<typeof handoffsEn> = {
  urgency: {
    critical: "Критично",
    high: "Срочно",
    normal: "Обычная",
    low: "Не срочно",
  },
  reason: {
    customer_request: "Клиент попросил человека",
    complaint: "Жалоба",
    vip_guest: "VIP-гость",
    non_standard_request: "Нестандартная просьба",
    unknown_answer: "Помощник не знал ответа",
    emergency: "Экстренный случай",
    sensitive_topic: "Деликатная тема",
    profile_rule: "Одно из ваших правил",
    unverified_numbers: "Непроверенные цифры",
  },
  status: {
    pending: "Уведомляем сотрудников",
    notified: "Сотрудники уведомлены",
    notification_failed: "Уведомление не доставлено",
    resolved: "Решено",
  },
  notificationFailedHint: "Сотрудники не получили уведомление. Перезвоните клиенту и проверьте контакты в настройках.",
  summaryCodes: {
    model_declined: "Помощник не стал отвечать на это сообщение.",
    model_unavailable: "Помощник был ненадолго недоступен и не смог ответить.",
    answer_unfinished: "Помощник не смог закончить ответ.",
    unverified_values: "Помощник не отправил ответ с цифрами или утверждениями, которых нет в данных вашего заведения.",
    call_booking_unverified_values:
      "Во время звонка помощник назвал цифры, которых нет в данных вашего заведения. Сверьте запись из этого звонка с расшифровкой.",
    call_request_unverified_values:
      "Во время звонка помощник назвал цифры, которых нет в данных вашего заведения. Сверьте заявку из этого звонка с расшифровкой.",
    reply_undelivered: "Ответ помощника не дошёл до клиента. Свяжитесь с ним другим способом.",
    data_erased: "Данные удалены по просьбе клиента.",
  },
  summaryCodesWithValues: {
    unverified_values: "Помощник не отправил ответ с цифрами или утверждениями, которых нет в данных вашего заведения ({values}).",
    call_booking_unverified_values:
      "Во время звонка помощник назвал цифры, которых нет в данных вашего заведения ({values}). Сверьте запись из этого звонка с расшифровкой.",
    call_request_unverified_values:
      "Во время звонка помощник назвал цифры, которых нет в данных вашего заведения ({values}). Сверьте заявку из этого звонка с расшифровкой.",
  },
  quote: {
    customer: "Сообщение клиента",
    reply: "Ответ, который не дошёл",
  },
};
