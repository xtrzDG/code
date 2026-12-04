/** `knowledge.aliases.*` in Russian: an item's names in the business's other languages (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { knowledgeAliasesEn } from "./knowledgeAliases.en";

export const knowledgeAliasesRu: Translation<typeof knowledgeAliasesEn> = {
  aliases: {
    title: "Названия на других языках",
    hint: "Клиенты спрашивают на своём языке. По этим названиям ищут так же, как по заголовку, а одобренные вами становятся вопросами-подсказками в чате на сайте.",
    listLabel: "Названия ({language})",
    none: "Пока нет названия ({language})",
    suggested: "Предложено",
    suggestedHint: "По предложенным названиям уже ищут, но клиенты увидят их только после того, как вы их примете.",
    accept: "Принять «{text}»",
    remove: "Удалить «{text}»",
    addLabel: "Добавить название ({language})",
    placeholder: "Название ({language})",
    add: "Добавить",
    tooLong: "Название может быть не длиннее 200 символов",
    duplicate: "Это название уже есть в списке",
    tooMany: "Не больше трёх названий на язык",
    suggest: "Предложить переводы",
    suggesting: "Подбираем…",
    saveTitleFirst: "Сначала сохраните новый заголовок, затем запросите переводы.",
    suggestedCount: {
      one: "Предложено {count} название: проверьте его ниже",
      few: "Предложено {count} названия: проверьте их ниже",
      many: "Предложено {count} названий: проверьте их ниже",
      other: "Предложено {count} названия: проверьте их ниже",
    },
    nothingSuggested: "Нечего предложить: для каждого языка уже есть название.",
  },
};
