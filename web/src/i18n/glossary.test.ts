/**
 * The cabinet's words, checked on the dictionaries themselves (this was the
 * screenshot tour's lint-texts step; a dictionary test catches the same
 * mistakes before anything is rendered):
 *
 * - every text is in its own script: no Cyrillic, Georgian or Hebrew in
 *   English, Spanish, French or Italian, no Georgian or Hebrew in Russian;
 * - the Italian glossary: the assistant is "assistente" (never a helper), and
 *   versions and autotests are words of the Assistant's advanced pages (and
 *   the platform admin) only; elsewhere an owner applies changes, sees
 *   updates and checks.
 *
 * - the Spanish, Russian and French glossaries (the translators' glossary
 *   of the five-language release): checked on the translated texts (a
 *   text still the same as English is placeholderTexts.test.ts's concern).
 *
 * The public landing page and its words are its own; the rules here are
 * for the cabinet.
 */

import { describe, expect, it } from "vitest";

import { en } from "./messages/en";
import { es } from "./messages/es";
import { fr } from "./messages/fr";
import { it as italian } from "./messages/it";
import { ru } from "./messages/ru";
import { lookupMessage, type MessageTree } from "./translate";

type Leaf = { path: string; text: string };

function leaves(tree: MessageTree, prefix = ""): Leaf[] {
  return Object.entries(tree).flatMap(([key, value]) =>
    typeof value === "string" ? [{ path: `${prefix}${key}`, text: value }] : value ? leaves(value, `${prefix}${key}.`) : [],
  );
}

/** Namespaces outside the cabinet (the public landing page). */
const NOT_CABINET = new Set(["landing"]);

/** The Assistant's advanced pages (updates, checks), the niche editor and the platform admin, where versions and autotests are named. */
const ADVANCED = new Set(["assistant", "admin", "adminSecurity", "adminSystem", "adminNiches"]);

const namespaceOf = (path: string) => path.split(".")[0] ?? "";

function cabinetLeaves(tree: MessageTree): Leaf[] {
  return leaves(tree).filter((leaf) => !NOT_CABINET.has(namespaceOf(leaf.path)));
}

/** The text people read: placeholders, links, addresses and code samples left out. */
function prose(text: string): string {
  return text
    .replace(/\{[^}]*\}/g, " ")
    .replace(/https?:\/\/\S+|[\w.+-]+@[\w-]+\.[\w.]+|`[^`]*`|<[^>]*>/g, " ")
    .replace(/[a-z0-9]+(_[a-z0-9]+)+/g, " ");
}

const CYRILLIC = /[А-Яа-яЁё]{3,}/;
const GEORGIAN = /[Ⴀ-ჿ]{3,}/;
const HEBREW = /[֐-׿]{3,}/;

const otherScript = (text: string) => CYRILLIC.test(text) || GEORGIAN.test(text) || HEBREW.test(text);
const notRussianScript = (text: string) => GEORGIAN.test(text) || HEBREW.test(text);

function offenders(tree: MessageTree, isWrong: (text: string) => boolean): string[] {
  return cabinetLeaves(tree)
    .filter((leaf) => isWrong(prose(leaf.text)))
    .map((leaf) => `${leaf.path}: ${leaf.text}`);
}

describe("texts are in their own language", () => {
  it("English has no Russian, Georgian or Hebrew", () => {
    expect(offenders(en, otherScript)).toEqual([]);
  });

  it("Italian has no Russian, Georgian or Hebrew", () => {
    expect(offenders(italian, otherScript)).toEqual([]);
  });

  it("Spanish and French have no Russian, Georgian or Hebrew; Russian no Georgian or Hebrew", () => {
    expect(offenders(es, otherScript)).toEqual([]);
    expect(offenders(fr, otherScript)).toEqual([]);
    expect(offenders(ru, notRussianScript)).toEqual([]);
  });
});

/** The cabinet texts a translator has already written (no longer the English placeholder). */
function translatedLeaves(tree: MessageTree): Leaf[] {
  return cabinetLeaves(tree).filter((leaf) => {
    const english = lookupMessage(en as unknown as MessageTree, leaf.path.replace(/\.(zero|one|two|few|many)$/, ".other"));
    return lookupMessage(en as unknown as MessageTree, leaf.path) !== leaf.text && english !== leaf.text;
  });
}

const wrongIn = (tree: MessageTree, pattern: RegExp) =>
  translatedLeaves(tree)
    .filter((leaf) => pattern.test(prose(leaf.text)))
    .map((leaf) => `${leaf.path}: ${leaf.text}`);

/**
 * A whole-word match for Spanish: JavaScript's \\b knows only ASCII letters,
 * so /\\bbot\\b/ would fire on «botón» and /\\bos\\s/ on «dueños clientes».
 */
const wholeWord = (alternatives: string) => new RegExp(`(?<![\\p{L}\\p{N}_])(${alternatives})(?![\\p{L}\\p{N}_])`, "iu");

describe("the Spanish glossary (neutral Latin American Spanish, «tú»)", () => {
  it("uses no Spain-only or regional words and never «vosotros»", () => {
    expect(wrongIn(es, wholeWord("vosotr[oa]s|vuestr[oa]s?|os\\s+\\p{L}+|coger|cogí|ordenador(es)?|móvil(es)?"))).toEqual([]);
  });

  it("calls the assistant «asistente», never a helper or a bot, and keeps «usted» out of the cabinet", () => {
    expect(wrongIn(es, wholeWord("ayudante|bot|chatbot"))).toEqual([]);
    // The chat's privacy notice speaks to customers, who may read «usted».
    expect(wrongIn(es, /\busted(es)?\b/i).filter((line) => !line.startsWith("privacyNotice."))).toEqual([]);
  });

  it("says «reserva» and «solicitud», never booking, lead or ticket", () => {
    // Booking.com is a brand name, as the hotels and rentals read it.
    expect(wrongIn(es, wholeWord("booking(?!\\.com)|bookings|leads?|tickets?"))).toEqual([]);
  });
});

describe("the Russian glossary («вы», natural Russian)", () => {
  it("writes «вы» in lowercase inside a sentence", () => {
    expect(wrongIn(ru, /[^.!?\n]\s(Вы|Вас|Вам|Вами|Ваш[а-я]*)(?![а-яё])/u)).toEqual([]);
  });

  it("uses Russian words, not anglicisms: no букинг, лид, тикет, дашборд, сэндбокс", () => {
    expect(wrongIn(ru, /(букинг|(?<![а-яё])лид(ы|ов|а)?(?![а-яё])|тикет|дашборд|сэндбокс|песочниц)/iu)).toEqual([]);
  });

  it("calls the assistant «помощник» in the cabinet, never a bot", () => {
    expect(wrongIn(ru, /(?<![а-яё])(чат-)?бот(а|ом|у|ы)?(?![а-яё])/iu)).toEqual([]);
  });

  it("quotes with «ёлочки», not English quotes", () => {
    expect(wrongIn(ru, /["“”][а-яё]/iu)).toEqual([]);
  });
});

describe("the French glossary («vous», French typography)", () => {
  it("puts a non-breaking space before : ; ? ! and inside « »", () => {
    expect(wrongIn(fr, / [:;?!»]|« /u)).toEqual([]);
  });

  it("addresses the owner as «vous», never «tu»", () => {
    expect(wrongIn(fr, /\b(tu|ton|ta|tes|toi)\b/i).filter((line) => !line.startsWith("privacyNotice."))).toEqual([]);
  });

  it("uses French words, not anglicisms: no booking, inbox, lead or ticket", () => {
    expect(wrongIn(fr, /\b(booking(?!\.com)|bookings|inbox|leads?|tickets?|dashboard)\b/i)).toEqual([]);
  });
});

describe("the Italian glossary", () => {
  const texts = cabinetLeaves(italian);

  it("calls the assistant 'assistente', never a helper", () => {
    const wrong = texts.filter((leaf) => /\baiutant[ei]\b/i.test(prose(leaf.text)));
    expect(wrong.map((leaf) => `${leaf.path}: ${leaf.text}`)).toEqual([]);
    expect(italian.common.tagline).toContain("assistente");
  });

  it("names versions and autotests only on the advanced pages (legal documents keep their versions)", () => {
    const wrong = texts.filter(
      (leaf) =>
        !ADVANCED.has(namespaceOf(leaf.path)) &&
        (/test automatic/i.test(leaf.text) || (/\bversion[ei]\b/i.test(leaf.text) && !/(^|\.)dpa[A-Za-z]*\.|document|legal/i.test(leaf.path))),
    );
    expect(wrong.map((leaf) => `${leaf.path}: ${leaf.text}`)).toEqual([]);
  });
});

describe("every text the cabinet's pages carry", () => {
  // A cabinet page holds its dictionary, and the DAST scan's rule 10099
  // (.github/workflows/zap.yml) reads "the package costs {price}" as an
  // ActionScript 3.0 declaration, `package <name> {`: a Medium finding.
  const ACTIONSCRIPT_PACKAGE = /\bpackage\s+[a-z0-9.]+\s*\{/i;

  it("never reads as source code to the scan", () => {
    const wrong = [en, es, ru, fr, italian].flatMap((tree) => leaves(tree).filter((leaf) => ACTIONSCRIPT_PACKAGE.test(leaf.text)));
    expect(wrong.map((leaf) => `${leaf.path}: ${leaf.text}`)).toEqual([]);
  });
});
