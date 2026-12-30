/** `securityNudge.*` texts of the owner's second-factor banner, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { securityNudgeEn } from "./securityNudge.en";

export const securityNudgeRu: Translation<typeof securityNudgeEn> = {
  title: "Защитите данные клиентов: включите второй фактор",
  description:
    "С ключом доступа или приложением-аутентификатором одного украденного кода входа не хватит, чтобы открыть ваш кабинет.",
  teamGrew:
    "Ваша команда выросла: доступ к данным клиентов есть у большего числа людей. Включите второй фактор.",
  action: "Включить",
  dismiss: "Не сейчас",
};
