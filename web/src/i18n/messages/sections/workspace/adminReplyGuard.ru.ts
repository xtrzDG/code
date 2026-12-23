/** `adminReplyGuard.*` texts of the reply-guard card on the platform admin's client page, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminReplyGuardEn } from "./adminReplyGuard.en";

export const adminReplyGuardRu: Translation<typeof adminReplyGuardEn> = {
  title: "Фильтр ответов, 7 дней",
  description:
    "Ответы, которые фильтр задержал, потому что цифры, утверждения или контакты не подтверждались данными бизнеса, и сообщения, которые пытались изменить инструкции помощника.",
  checked: "Проверено ответов",
  heldBack: "Задержано",
  heldBackShare: "{share} ответов",
  rewritten: "Переписано один раз",
  handedOff: "Передано сотрудникам",
  injectionFlags: "Попытки инъекций",
  heldBackNote:
    "Фильтр задержал как минимум каждый шестой ответ. Проверьте сведения и цены бизнеса: помощнику не хватает того, о чём спрашивают клиенты.",
  probedNote:
    "Кто-то упорно пытается изменить инструкции помощника. После трёх попыток контакт блокируется на сутки; посмотрите разговоры.",
  empty: "За последние 7 дней проверенных ответов нет.",
  issueLabel: "Всплеск в фильтре ответов",
  /** The card folded into a row on a phone. */
  fold: "Задержано {share}",
};
