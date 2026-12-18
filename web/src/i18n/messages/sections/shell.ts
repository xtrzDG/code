/**
 * Texts of the cabinet's frame: the five sections and the navigation,
 * the user menu and installing the app, "Create an AI assistant" before
 * the assistant exists, the offline page, the live cabinet and the
 * phone's compact page chrome, the notice of a new data processing
 * agreement, and closing a business or deleting an account.
 *
 * Top-level keys are namespaces. They are spread into the dictionaries of
 * every locale, so they must not clash with the namespaces of the other
 * dictionaries. The other languages are type-checked against `en`.
 *
 * Each namespace lives in its own file per language under `./shell/`; this
 * file composes them.
 */

import type { Translation } from "../../translate";
import { accountEn } from "./shell/account.en";
import { appEn } from "./shell/app.en";
import { chromeEn } from "./shell/chrome.en";
import { closureIt } from "./shell/closure.it";
import { closureEn } from "./shell/closure.en";
import { dpaNoticeEn } from "./shell/dpaNotice.en";
import { liveEn } from "./shell/live.en";
import { navigationEn } from "./shell/navigation.en";
import { setupEn } from "./shell/setup.en";
import { accountIt } from "./shell/account.it";
import { appIt } from "./shell/app.it";
import { chromeIt } from "./shell/chrome.it";
import { dpaNoticeIt } from "./shell/dpaNotice.it";
import { liveIt } from "./shell/live.it";
import { navigationIt } from "./shell/navigation.it";
import { setupIt } from "./shell/setup.it";
import { closureEs } from "./shell/closure.es";
import { accountEs } from "./shell/account.es";
import { appEs } from "./shell/app.es";
import { chromeEs } from "./shell/chrome.es";
import { dpaNoticeEs } from "./shell/dpaNotice.es";
import { liveEs } from "./shell/live.es";
import { navigationEs } from "./shell/navigation.es";
import { setupEs } from "./shell/setup.es";
import { closureRu } from "./shell/closure.ru";
import { accountRu } from "./shell/account.ru";
import { appRu } from "./shell/app.ru";
import { chromeRu } from "./shell/chrome.ru";
import { dpaNoticeRu } from "./shell/dpaNotice.ru";
import { liveRu } from "./shell/live.ru";
import { navigationRu } from "./shell/navigation.ru";
import { setupRu } from "./shell/setup.ru";
import { closureFr } from "./shell/closure.fr";
import { accountFr } from "./shell/account.fr";
import { appFr } from "./shell/app.fr";
import { chromeFr } from "./shell/chrome.fr";
import { dpaNoticeFr } from "./shell/dpaNotice.fr";
import { liveFr } from "./shell/live.fr";
import { navigationFr } from "./shell/navigation.fr";
import { setupFr } from "./shell/setup.fr";

export const shellEn = {
  navigation: navigationEn,
  account: accountEn,
  setup: setupEn,
  app: appEn,
  live: liveEn,
  chrome: chromeEn,
  dpaNotice: dpaNoticeEn,
  closure: closureEn,
} as const;

export const shellIt: Translation<typeof shellEn> = {
  navigation: navigationIt,
  account: accountIt,
  setup: setupIt,
  app: appIt,
  live: liveIt,
  chrome: chromeIt,
  dpaNotice: dpaNoticeIt,
  closure: closureIt,
};

export const shellEs: Translation<typeof shellEn> = {
  navigation: navigationEs,
  account: accountEs,
  setup: setupEs,
  app: appEs,
  live: liveEs,
  chrome: chromeEs,
  dpaNotice: dpaNoticeEs,
  closure: closureEs,
};

export const shellRu: Translation<typeof shellEn> = {
  navigation: navigationRu,
  account: accountRu,
  setup: setupRu,
  app: appRu,
  live: liveRu,
  chrome: chromeRu,
  dpaNotice: dpaNoticeRu,
  closure: closureRu,
};

export const shellFr: Translation<typeof shellEn> = {
  navigation: navigationFr,
  account: accountFr,
  setup: setupFr,
  app: appFr,
  live: liveFr,
  chrome: chromeFr,
  dpaNotice: dpaNoticeFr,
  closure: closureFr,
};
