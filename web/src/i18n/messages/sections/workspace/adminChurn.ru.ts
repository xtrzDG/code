/** `adminChurn.*` texts of the platform admin's Metrics page, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminChurnEn } from "./adminChurn.en";

export const adminChurnRu: Translation<typeof adminChurnEn> = {
  title: "Почему владельцы отказываются",
  description:
    "Отмены подписки за период по причине, которую выбрал владелец, предложения, принятые вместо отмены, сезонные паузы и сообщения, отправленные через 14 и 30 дней после отмены.",
  empty: "За этот период не было отмен, предложений или пауз.",
  stats: {
    cancellations: "Отменили",
    saved: "Остались с предложением",
    pausesScheduled: "Запланировано пауз",
    pausesEnded: "Пауз завершилось",
    winBackSent: "Сообщения о возврате",
    returned: "Вернулись после сообщения",
  },
  reason: "Причина",
  cancelled: "Отменили",
  tookOffer: "Приняли предложение",
  noReason: "Не спрашивали (до появления вопроса)",
  offersTitle: "Принятые предложения",
  commentsTitle: "Словами владельцев",
  openClient: "Открыть клиента",
};
