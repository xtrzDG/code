/** `assistantComparison.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantComparisonEn } from "./assistantComparison.en";

export const assistantComparisonRu: Translation<typeof assistantComparisonEn> = {
  comparison: {
    title: "Сравнение с действующим обновлением {number}",
    description: "Сравниваются только сценарии, которые прошли оба обновления.",
    shared: "Сравнено сценариев: {count}",
    averageScore: "Средний балл",
    averageWas: "Действующее обновление: {score}",
    newFailures: "Новые проблемы",
    fixed: "Исправлено",
    newFailuresHint: "Эти сценарии проходили на действующем обновлении, а теперь не проходят.",
    fixedHint: "Эти сценарии не проходили на действующем обновлении, а теперь проходят.",
    scoreDrops: "Баллы снизились",
    scoreRises: "Баллы выросли",
    criteria: "По критериям",
    scenario: "{name} · {language}",
    phoneScenario: "{name} · {channel} · {language}",
    scoreMove: "{from} → {to}",
    outcomeMove: "было: {from}, стало: {to}",
    noChanges: "По сравнению с действующим обновлением ничего не изменилось: новых проблем нет, и ни один балл не сдвинулся на полбалла или больше.",
    noShared: "У этого прогона и прогона действующего обновления пока нет общих сценариев.",
    plays: {
      one: "Пройдено: {passed} из {played} прогона",
      few: "Пройдено: {passed} из {played} прогонов",
      many: "Пройдено: {passed} из {played} прогонов",
      other: "Пройдено: {passed} из {played} прогона",
    },
    playsHint: "Важные сценарии прогоняются несколько раз; каждый прогон должен пройти.",
  },
};
