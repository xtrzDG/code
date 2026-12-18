/** `messageDelivery.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { messageDeliveryEn } from "./messageDelivery.en";

export const messageDeliveryRu: Translation<typeof messageDeliveryEn> = {
  label: "Доставка",
  states: {
    sending: "Отправляем…",
    retrying: "Ещё не доставлено, пробуем снова",
    delivered: "Доставлено",
    failed: "Не доставлено",
  },
  nextAttempt: "следующая попытка в {time}",
  reasons: {
    rate_limited: "мессенджер попросил подождать",
    provider_unavailable: "мессенджер не ответил",
    recipient_refused: "мессенджер отклонил сообщение (возможно, клиент заблокировал бизнес или закрылось 24-часовое окно)",
    template_rejected: "WhatsApp не принял шаблон сообщения",
    channel_disconnected: "канал больше не подключён",
    credential_rejected: "доступ к каналу перестал работать: подключите его заново в разделе «Каналы»",
    not_configured: "нет канала, через который можно отправить это сообщение",
    expired: "сообщение устарело, прежде чем его удалось отправить",
  },
};
