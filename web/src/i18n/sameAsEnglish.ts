/**
 * Texts that may stay byte-identical to English in a translated
 * dictionary: the allowlist of the placeholder guard
 * (placeholderTexts.test.ts). Spanish, Russian and French started as copies
 * of the English texts; the guard fails on every text still the same as
 * English unless it is listed here.
 *
 * Keep it minimal. A text without letters ("{count}", "{a} · {b}", a URL
 * or an e-mail address only) needs no entry. Everything else is listed by
 * its exact English value with the languages that keep it: brand and
 * product names, acronyms, file formats. A word that only happens to be
 * the same in one language (Spanish "No", French "Budget") goes in
 * SAME_BY_KEY, by its dictionary path, once a translator has checked it.
 */

import type { Locale } from "./config";

/** The languages whose dictionaries start as English placeholders. */
export const PLACEHOLDER_LOCALES = ["es", "ru", "fr"] as const satisfies readonly Locale[];

export type PlaceholderLocale = (typeof PLACEHOLDER_LOCALES)[number];

const ALL: readonly PlaceholderLocale[] = PLACEHOLDER_LOCALES;

/** English values every listed language keeps as they are. */
export const SAME_BY_VALUE: Readonly<Record<string, readonly PlaceholderLocale[]>> = {
  // The product and the services it connects: names, never translated.
  "Assistant Workshop": ALL,
  WhatsApp: ALL,
  Telegram: ALL,
  Instagram: ALL,
  Messenger: ALL,
  Viber: ALL,
  "Google Calendar": ALL,
  "Cal.com": ALL,
  Stripe: ALL,
  Flitt: ALL,
  "Meta (WhatsApp, Messenger, Instagram)": ALL,
  "Instagram: @{username}": ALL,
  // Acronyms and formats read the same everywhere.
  SMS: ALL,
  VIP: ALL,
  PNG: ALL,
  SVG: ALL,
  MRR: ALL,
  ARPA: ALL,
  LCP: ALL,
  INP: ALL,
  CLS: ALL,
  p75: ALL,
  SEV1: ALL,
  SEV2: ALL,
  SEV3: ALL,
  "HTTP {code}": ALL,
  "Web Vitals": ALL,
  "M{offset}": ALL,
  "v{number} · {date}": ALL,
  "123456789:AA…": ALL,
};

/** Dictionary paths a translator checked and kept in English for one language. */
export const SAME_BY_KEY: Readonly<Record<PlaceholderLocale, readonly string[]>> = {
  es: [
    // Spanish words spelled as in English: "No", the plan word, WhatsApp's "Sticker".
    "common.no",
    "conversationMedia.kinds.sticker",
    "admin.columns.plan",
    "admin.detail.facts.plan",
    // Plan names stay (glossary row 52).
    "workspace.plans.chat",
    "workspace.plans.plus",
    // Unit symbols are international: min, h, ms, KB, MB, GB, TB, EUR.
    "dashboard.usage.minutes.one",
    "dashboard.usage.minutes.other",
    "setupGuide.minutes",
    "knowledge.items.minutes",
    "profileEdit.offer.durationShort",
    "profileEdit.offer.compact.minutes.one",
    "profileEdit.offer.compact.minutes.other",
    "knowledge.resources.slotValue",
    "reports.duration.hoursMinutes",
    "reports.duration.minutes",
    "inboxTriage.age.minutes",
    "inboxTriage.age.hours",
    "billing.usage.overageValue",
    "admin.minutesShort",
    "adminReplySpeed.minutes",
    "adminSystem.duration.minutes.one",
    "adminSystem.duration.minutes.other",
    "adminSystem.duration.hours.one",
    "adminSystem.duration.hours.other",
    "adminMetrics.vitals.milliseconds",
    "adminMetrics.mrr.rate",
    "adminSystem.bytes.kb",
    "adminSystem.bytes.mb",
    "adminSystem.bytes.gb",
    "adminSystem.bytes.tb",
    "dataExports.full.sizeKb",
    "dataExports.full.sizeMb",
  ],
  // Plan names stay as they are (glossary: «тариф Chat», «тариф Plus»).
  ru: ["workspace.plans.chat", "workspace.plans.plus"],
  fr: [
    // Plan names stay (glossary row 52).
    "workspace.plans.chat",
    "workspace.plans.plus",
    // French words spelled as in English, checked by the French reviewer:
    // e-mail, table, test, conversation(s), place, total, minutes,
    // assistant, segments, notifications, webhooks.
    "auth.methodEmail",
    "auth.deliveryChannels.email",
    "tunnelTeam.people.channels.email",
    "onboarding.booking.resourceKinds.table",
    "insights.testBadge",
    "bookingCalendar.block.test",
    "bookingCalendar.panel.conversation",
    "bookingCalendar.week.place",
    "value.hero.conversations.one",
    "value.hero.conversations.other",
    "reports.rows.conversations",
    "inbox.viewCount.one",
    "inbox.viewCount.other",
    "sources.columns.conversations",
    "sources.total",
    "dataExports.csv.tables.conversations",
    "customers.timeline.conversation",
    "palette.groups.conversations",
    "brands.overview.conversations",
    "formFields.time.minutes",
    "navigation.sections.assistant",
    "navigation.pages.customersSegments",
    "navigation.pages.settingsNotifications",
    "apiIntegrations.webhooks.title",
    // Unit symbols are international: min, h.
    "reports.duration.minutes",
    "inboxTriage.age.minutes",
    "inboxTriage.age.hours",
    "billing.usage.overageValue",
  ],
};

/** A text with no letters outside its placeholders, links and addresses: nothing to translate. */
export function hasNoWords(text: string): boolean {
  const words = text
    .replace(/\{[^}]*\}/g, " ")
    .replace(/https?:\/\/\S+|[\w.+-]+@[\w-]+\.[\w.]+/g, " ");
  return !/\p{L}/u.test(words);
}

/** Whether `text`, still the English one at `path`, may stay so in `locale`. */
export function mayStayEnglish(locale: PlaceholderLocale, path: string, text: string): boolean {
  return hasNoWords(text) || (SAME_BY_VALUE[text]?.includes(locale) ?? false) || SAME_BY_KEY[locale].includes(path);
}
