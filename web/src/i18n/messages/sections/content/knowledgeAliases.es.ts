/** `knowledge.aliases.*` in Spanish: an item's names in the business's other languages (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { knowledgeAliasesEn } from "./knowledgeAliases.en";

export const knowledgeAliasesEs: Translation<typeof knowledgeAliasesEn> = {
  aliases: {
    title: "Nombres en otros idiomas",
    hint: "Los clientes preguntan en su propio idioma. Estos nombres se buscan igual que el título, y los que apruebes se convierten en preguntas iniciales del chat de tu sitio web.",
    listLabel: "Nombres en {language}",
    none: "Todavía no hay nombre en {language}",
    suggested: "Sugeridos",
    suggestedHint: "Los nombres sugeridos ya se buscan, pero los clientes solo los ven cuando los aceptas.",
    accept: "Aceptar “{text}”",
    remove: "Quitar “{text}”",
    addLabel: "Agregar un nombre en {language}",
    placeholder: "Nombre en {language}",
    add: "Agregar",
    tooLong: "Un nombre puede tener como máximo 200 caracteres",
    duplicate: "Este nombre ya está en la lista",
    tooMany: "Como máximo tres nombres por idioma",
    suggest: "Sugerir traducciones",
    suggesting: "Buscando sugerencias…",
    saveTitleFirst: "Guarda primero el título nuevo y luego pide las traducciones.",
    suggestedCount: {
      one: "{count} nombre sugerido: revísalo abajo",
      other: "{count} nombres sugeridos: revísalos abajo",
    },
    nothingSuggested: "Nada nuevo que sugerir: todos los idiomas ya tienen un nombre.",
  },
};
