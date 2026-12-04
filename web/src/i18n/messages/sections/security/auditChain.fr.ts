/** `auditChain.*` texts of the audit log tamper check, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { auditChainEn } from "./auditChain.en";

export const auditChainFr: Translation<typeof auditChainEn> = {
  title: "Contrôle d’intégrité",
  status: {
    unchecked: "Pas encore contrôlé",
    unsealed: "Aucune entrée scellée pour l’instant",
    intact: "Intègre",
    broken: "Modifié",
  },
  verdict: {
    unchecked: "Chaque nouvelle entrée est scellée avec la précédente. Le premier contrôle quotidien a lieu dans la journée.",
    unsealed: "Les entrées sont scellées à partir de la première écrite après le début du scellement, et le dernier contrôle n’en a encore trouvé aucune. Les entrées écrites avant ne sont pas scellées.",
    intact: "Chaque entrée écrite depuis le début du scellement est scellée avec la précédente, et le contrôle quotidien les a toutes trouvées telles qu’elles ont été écrites. Les entrées écrites avant ne sont pas scellées.",
    broken: "Le contrôle quotidien a trouvé un problème à l’entrée {position} : {problem}. L’équipe de la plateforme a été alertée.",
  },
  problems: {
    hash_mismatch: "elle a été modifiée",
    link_broken: "une entrée précédente a été modifiée, supprimée ou ajoutée",
    position_gap: "elle a été supprimée",
    head_lost: "les entrées les plus récentes ont été tronquées ou réécrites",
    checkpoint_mismatch: "des entrées supprimées après la durée de conservation sont réapparues",
  },
  checkedAt: "Contrôlé {when}",
  verifiedThrough: "Contrôlé jusqu’à l’entrée {position}",
  purgedThrough: "Les entrées jusqu’à la {position} ont été supprimées après la durée de conservation",
};
