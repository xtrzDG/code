/** `auditChain.*` texts of the audit log tamper check, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { auditChainEn } from "./auditChain.en";

export const auditChainRu: Translation<typeof auditChainEn> = {
  title: "Проверка на подделку",
  status: {
    unchecked: "Ещё не проверено",
    unsealed: "Запечатанных записей пока нет",
    intact: "Не изменён",
    broken: "Изменён",
  },
  verdict: {
    unchecked: "Каждая новая запись запечатывается вместе с предыдущей. Первая ежедневная проверка пройдёт в течение суток.",
    unsealed: "Записи запечатываются начиная с первой, сделанной после включения печати, и последняя проверка таких ещё не нашла. Более ранние записи не запечатаны.",
    intact: "Каждая запись с момента включения печати запечатана вместе с предыдущей, и ежедневная проверка нашла все их в том виде, в каком они были сделаны. Более ранние записи не запечатаны.",
    broken: "Ежедневная проверка нашла проблему в записи {position}: {problem}. Команда платформы уже оповещена.",
  },
  problems: {
    hash_mismatch: "запись изменили",
    link_broken: "одну из предыдущих записей изменили, удалили или добавили",
    position_gap: "запись удалили",
    head_lost: "последние записи обрезаны или переписаны",
    checkpoint_mismatch: "вернулись записи, удалённые по истечении срока хранения",
  },
  checkedAt: "Проверено {when}",
  verifiedThrough: "Проверено до записи {position}",
  purgedThrough: "Записи до {position} удалены по истечении срока хранения",
};
