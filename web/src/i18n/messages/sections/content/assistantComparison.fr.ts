/** `assistantComparison.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantComparisonEn } from "./assistantComparison.en";

export const assistantComparisonFr: Translation<typeof assistantComparisonEn> = {
  comparison: {
    title: "Comparaison avec la mise à jour en ligne {number}",
    description: "Seuls les scénarios joués par les deux mises à jour sont comparés.",
    shared: "Scénarios comparés : {count}",
    averageScore: "Note moyenne",
    averageWas: "Mise à jour en ligne : {score}",
    newFailures: "Nouveaux problèmes",
    fixed: "Corrigés",
    newFailuresHint: "Ils réussissaient avec la mise à jour en ligne et ne réussissent plus.",
    fixedHint: "Ils échouaient avec la mise à jour en ligne et réussissent maintenant.",
    scoreDrops: "Notes en baisse",
    scoreRises: "Notes en hausse",
    criteria: "Par critère",
    scenario: "{name} · {language}",
    phoneScenario: "{name} · {channel} · {language}",
    scoreMove: "{from} → {to}",
    outcomeMove: "{from} avant, {to} maintenant",
    noChanges: "Rien n’a changé par rapport à la mise à jour en ligne : aucun nouveau problème, et aucune note n’a varié d’un demi-point ou plus.",
    noShared: "Cette série et celle de la mise à jour en ligne n’ont encore aucun scénario en commun.",
    plays: { one: "{passed} passage réussi sur {played}", other: "{passed} passages réussis sur {played}" },
    playsHint: "Les scénarios importants sont joués plusieurs fois ; chaque passage doit réussir.",
  },
};
