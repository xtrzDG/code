import type { Locale } from "../config";
import { mergeMessages, type MessageTree } from "../translate";
import { en } from "./en";
import { es } from "./es";
import { fr } from "./fr";
import { it } from "./it";
import { ru } from "./ru";

export const DICTIONARIES: Record<Locale, MessageTree> = { en, es, ru, fr, it };

export const FALLBACK_MESSAGES: MessageTree = en;

/** The dictionary of a language with English filled in for missing texts. */
export function getMessages(locale: Locale): MessageTree {
  return locale === "en" ? en : mergeMessages(en, DICTIONARIES[locale]);
}
