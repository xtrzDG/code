/** `assistantComparison.*` in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantComparisonEn } from "./assistantComparison.en";

export const assistantComparisonEs: Translation<typeof assistantComparisonEn> = {
  comparison: {
    title: "Comparación con la actualización en vivo {number}",
    description: "Solo se comparan los escenarios que ejecutaron ambas actualizaciones.",
    shared: "Escenarios comparados: {count}",
    averageScore: "Puntuación media",
    averageWas: "Actualización en vivo: {score}",
    newFailures: "Problemas nuevos",
    fixed: "Resueltos",
    newFailuresHint: "Estos se superaban con la actualización en vivo y ahora no.",
    fixedHint: "Estos no se superaban con la actualización en vivo y ahora sí.",
    scoreDrops: "Puntuaciones que bajaron",
    scoreRises: "Puntuaciones que subieron",
    criteria: "Por criterio",
    scenario: "{name} · {language}",
    phoneScenario: "{name} · {channel} · {language}",
    scoreMove: "{from} → {to}",
    outcomeMove: "{from} antes, {to} ahora",
    noChanges: "Nada cambió respecto a la actualización en vivo: ningún problema nuevo y ninguna puntuación se movió medio punto o más.",
    noShared: "Esta ejecución y la de la actualización en vivo todavía no tienen escenarios en común.",
    plays: { one: "{passed} de {played} ejecución superada", other: "{passed} de {played} ejecuciones superadas" },
    playsHint: "Los escenarios importantes se ejecutan más de una vez; cada ejecución debe superarse.",
  },
};
