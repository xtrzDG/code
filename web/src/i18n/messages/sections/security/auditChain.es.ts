/** `auditChain.*` texts of the audit log tamper check, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { auditChainEn } from "./auditChain.en";

export const auditChainEs: Translation<typeof auditChainEn> = {
  title: "Verificación contra manipulaciones",
  status: {
    unchecked: "Sin verificar todavía",
    unsealed: "Todavía no hay entradas selladas",
    intact: "Intacto",
    broken: "Modificado",
  },
  verdict: {
    unchecked: "Cada entrada nueva se sella junto con la anterior. La primera verificación diaria se hace en menos de un día.",
    unsealed: "Las entradas se sellan a partir de la primera escrita después de que empezó el sellado, y la última verificación todavía no encontró ninguna. Las entradas escritas antes no están selladas.",
    intact: "Cada entrada escrita desde que empezó el sellado está sellada junto con la anterior, y la verificación diaria las encontró todas tal como se escribieron. Las entradas escritas antes no están selladas.",
    broken: "La verificación diaria encontró un problema en la entrada {position}: {problem}. Se avisó al equipo de la plataforma.",
  },
  problems: {
    hash_mismatch: "se modificó",
    link_broken: "se modificó, eliminó o agregó una entrada anterior",
    position_gap: "se eliminó",
    head_lost: "las entradas más recientes se cortaron o se reescribieron",
    checkpoint_mismatch: "volvieron a aparecer entradas eliminadas tras el plazo de conservación",
  },
  checkedAt: "Verificado: {when}",
  verifiedThrough: "Verificado hasta la entrada {position}",
  purgedThrough: "Las entradas hasta la {position} se eliminaron tras el plazo de conservación",
};
