/**
 * Texts of the cabinet sections: Knowledge base and the assistant (test chat, versions, autotests, publishing).
 *
 * Top-level keys are namespaces (one per section, e.g. `bookings`). They are
 * spread into en.ts and it.ts, so they must not clash
 * with the namespaces of the other dictionaries. The other languages are
 * type-checked against `en`.
 *
 * Each namespace (a large one in a few parts) lives in its own file per
 * language under `./content/`; this file composes them.
 */

import type { Translation } from "../../translate";
import { assistantEn } from "./content/assistant.en";
import { assistantChatEn } from "./content/assistantChat.en";
import { assistantChecksEn } from "./content/assistantChecks.en";
import { assistantComparisonEn } from "./content/assistantComparison.en";
import { knowledgeAliasesEn } from "./content/knowledgeAliases.en";
import { knowledgeAliasesIt } from "./content/knowledgeAliases.it";
import { knowledgeEn } from "./content/knowledge.en";
import { knowledgeOfferEn } from "./content/knowledgeOffer.en";
import { knowledgeResourcesEn } from "./content/knowledgeResources.en";
import { knowledgeWebsiteEn } from "./content/knowledgeWebsite.en";
import { assistantIt } from "./content/assistant.it";
import { assistantChatIt } from "./content/assistantChat.it";
import { assistantChecksIt } from "./content/assistantChecks.it";
import { assistantComparisonIt } from "./content/assistantComparison.it";
import { knowledgeIt } from "./content/knowledge.it";
import { knowledgeOfferIt } from "./content/knowledgeOffer.it";
import { knowledgeResourcesIt } from "./content/knowledgeResources.it";
import { knowledgeWebsiteIt } from "./content/knowledgeWebsite.it";
import { knowledgeAliasesEs } from "./content/knowledgeAliases.es";
import { assistantEs } from "./content/assistant.es";
import { assistantChatEs } from "./content/assistantChat.es";
import { assistantChecksEs } from "./content/assistantChecks.es";
import { assistantComparisonEs } from "./content/assistantComparison.es";
import { knowledgeEs } from "./content/knowledge.es";
import { knowledgeOfferEs } from "./content/knowledgeOffer.es";
import { knowledgeResourcesEs } from "./content/knowledgeResources.es";
import { knowledgeWebsiteEs } from "./content/knowledgeWebsite.es";
import { knowledgeAliasesRu } from "./content/knowledgeAliases.ru";
import { assistantRu } from "./content/assistant.ru";
import { assistantChatRu } from "./content/assistantChat.ru";
import { assistantChecksRu } from "./content/assistantChecks.ru";
import { assistantComparisonRu } from "./content/assistantComparison.ru";
import { knowledgeRu } from "./content/knowledge.ru";
import { knowledgeOfferRu } from "./content/knowledgeOffer.ru";
import { knowledgeResourcesRu } from "./content/knowledgeResources.ru";
import { knowledgeWebsiteRu } from "./content/knowledgeWebsite.ru";
import { knowledgeAliasesFr } from "./content/knowledgeAliases.fr";
import { assistantFr } from "./content/assistant.fr";
import { assistantChatFr } from "./content/assistantChat.fr";
import { assistantChecksFr } from "./content/assistantChecks.fr";
import { assistantComparisonFr } from "./content/assistantComparison.fr";
import { knowledgeFr } from "./content/knowledge.fr";
import { knowledgeOfferFr } from "./content/knowledgeOffer.fr";
import { knowledgeResourcesFr } from "./content/knowledgeResources.fr";
import { knowledgeWebsiteFr } from "./content/knowledgeWebsite.fr";

export const contentEn = {
  knowledge: { ...knowledgeEn, ...knowledgeResourcesEn, ...knowledgeWebsiteEn, ...knowledgeOfferEn, ...knowledgeAliasesEn },
  assistant: { ...assistantEn, ...assistantChecksEn, ...assistantComparisonEn, ...assistantChatEn },
} as const;

export const contentIt: Translation<typeof contentEn> = {
  knowledge: { ...knowledgeIt, ...knowledgeResourcesIt, ...knowledgeWebsiteIt, ...knowledgeOfferIt, ...knowledgeAliasesIt },
  assistant: { ...assistantIt, ...assistantChecksIt, ...assistantComparisonIt, ...assistantChatIt },
};

export const contentEs: Translation<typeof contentEn> = {
  knowledge: { ...knowledgeEs, ...knowledgeResourcesEs, ...knowledgeWebsiteEs, ...knowledgeOfferEs, ...knowledgeAliasesEs },
  assistant: { ...assistantEs, ...assistantChecksEs, ...assistantComparisonEs, ...assistantChatEs },
};

export const contentRu: Translation<typeof contentEn> = {
  knowledge: { ...knowledgeRu, ...knowledgeResourcesRu, ...knowledgeWebsiteRu, ...knowledgeOfferRu, ...knowledgeAliasesRu },
  assistant: { ...assistantRu, ...assistantChecksRu, ...assistantComparisonRu, ...assistantChatRu },
};

export const contentFr: Translation<typeof contentEn> = {
  knowledge: { ...knowledgeFr, ...knowledgeResourcesFr, ...knowledgeWebsiteFr, ...knowledgeOfferFr, ...knowledgeAliasesFr },
  assistant: { ...assistantFr, ...assistantChecksFr, ...assistantComparisonFr, ...assistantChatFr },
};
