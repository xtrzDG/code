/** `knowledge.aliases.*` in French: an item's names in the business's other languages (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { knowledgeAliasesEn } from "./knowledgeAliases.en";

export const knowledgeAliasesFr: Translation<typeof knowledgeAliasesEn> = {
  aliases: {
    title: "Noms dans d’autres langues",
    hint: "Les clients posent leurs questions dans leur propre langue. Ces noms sont recherchés comme le titre, et ceux que vous approuvez deviennent des questions de départ du chat de votre site.",
    listLabel: "Noms en {language}",
    none: "Pas encore de nom en {language}",
    suggested: "Suggestions",
    suggestedHint: "Les noms suggérés sont déjà recherchés, mais les clients ne les voient qu’après votre validation.",
    accept: "Accepter « {text} »",
    remove: "Supprimer « {text} »",
    addLabel: "Ajouter un nom en {language}",
    placeholder: "Nom en {language}",
    add: "Ajouter",
    tooLong: "Un nom ne peut pas dépasser 200 caractères",
    duplicate: "Ce nom figure déjà dans la liste",
    tooMany: "Trois noms au maximum par langue",
    suggest: "Suggérer des traductions",
    suggesting: "Recherche de suggestions…",
    saveTitleFirst: "Enregistrez d’abord le nouveau titre, puis demandez les traductions.",
    suggestedCount: {
      one: "{count} nom suggéré : vérifiez-le ci-dessous",
      other: "{count} noms suggérés : vérifiez-les ci-dessous",
    },
    nothingSuggested: "Rien de nouveau à suggérer : chaque langue a déjà un nom.",
  },
};
