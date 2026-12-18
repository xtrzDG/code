/** `quality.*` texts of production quality (the nightly judge's scores), in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { qualityEn } from "./quality.en";

export const qualityRu: Translation<typeof qualityEn> = {
  admin: {
    title: "Качество разговоров, 30 дней",
    description: "Каждую ночь AI-оценщик оценивает небольшую выборку настоящих разговоров по пяти критериям проверок. Только оценки, без текста клиентов.",
    empty: "За последние 30 дней ни один разговор не оценивался.",
    average: "Среднее, 30 дней",
    lastWeek: "Последние 7 дней",
    previousWeek: "7 дней до этого: {score}",
    judged: "Оценено разговоров",
    dropping: "Снижение на {percent}%",
    droppingNote: "Оценки за последнюю неделю на {percent}% ниже, чем за предыдущую. Откройте ниже разговоры с самыми низкими оценками и последнее обновление клиента.",
    scoreValue: "{score} / 5",
    trendLabel: "Средняя оценка по дням, последние 30 дней",
    noScoresDay: "{date}: не оценивалось",
    dayValue: "{date}: {score} / 5, разговоров: {count}",
    showTable: "Показать таблицей",
    day: "День",
    count: "Оценено",
    lowestTitle: "Разговоры с самыми низкими оценками",
    lowestCaption: "Пять самых низких оценок за 30 дней",
    judgedAt: "Оценён",
    channel: "Канал",
    language: "Язык",
    score: "Оценка",
    weak: "Слабые места",
    noWeak: "Нет ниже 4",
  },
  conversation: {
    title: "Оценка AI-оценщика",
    description: "Этот разговор попал в ночную выборку для оценки качества.",
    judgedAt: "Оценён {date}",
    notes: "Замечания",
  },
};
