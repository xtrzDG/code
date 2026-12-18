/** `workspaceCommon.*` texts shared by channels, billing, settings and the admin, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { workspaceCommonEn } from "./common.en";

export const workspaceCommonRu: Translation<typeof workspaceCommonEn> = {
  copy: "Скопировать",
  copied: "Скопировано",
  copyFailed: "Не удалось скопировать. Выделите текст и скопируйте вручную.",
  ownerOnlyChange: "Изменить это может только владелец. Посмотреть можно.",
  ownerOnlyTitle: "Только для владельца",
  ownerOnlyDescription: "Этот раздел видит только владелец заведения.",
  loadMore: "Показать ещё",
  usage: {
    notIncluded: "Не входит",
  },
  plans: {
    chat: "Тариф Small",
    voice_and_chat: "Тариф Medium",
    plus: "Тариф Large",
  },
};
