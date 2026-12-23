/**
 * Texts of the public site around the cabinet: the landing page's live
 * demo and value calculator, the pages of each kind of business, the
 * legal and contact pages and the honest price notes.
 *
 * Top-level keys are namespaces; they are spread into the dictionaries
 * of every locale. The other languages are type-checked against `en`.
 */

import type { Translation } from "../../translate";
import { accessibilityEn } from "./site/accessibility.en";
import { accessibilityIt } from "./site/accessibility.it";
import { cookieConsentEn } from "./site/cookieConsent.en";
import { cookieConsentIt } from "./site/cookieConsent.it";
import { legalPagesEn } from "./site/legalPages.en";
import { nichePageEn } from "./site/nichePage.en";
import { publicDemoEn } from "./site/publicDemo.en";
import { publicPricingEn } from "./site/publicPricing.en";
import { roiEn } from "./site/roi.en";
import { legalPagesIt } from "./site/legalPages.it";
import { nichePageIt } from "./site/nichePage.it";
import { publicDemoIt } from "./site/publicDemo.it";
import { publicPricingIt } from "./site/publicPricing.it";
import { roiIt } from "./site/roi.it";
import { accessibilityEs } from "./site/accessibility.es";
import { cookieConsentEs } from "./site/cookieConsent.es";
import { legalPagesEs } from "./site/legalPages.es";
import { nichePageEs } from "./site/nichePage.es";
import { publicDemoEs } from "./site/publicDemo.es";
import { publicPricingEs } from "./site/publicPricing.es";
import { roiEs } from "./site/roi.es";
import { accessibilityRu } from "./site/accessibility.ru";
import { cookieConsentRu } from "./site/cookieConsent.ru";
import { legalPagesRu } from "./site/legalPages.ru";
import { nichePageRu } from "./site/nichePage.ru";
import { publicDemoRu } from "./site/publicDemo.ru";
import { publicPricingRu } from "./site/publicPricing.ru";
import { roiRu } from "./site/roi.ru";
import { accessibilityFr } from "./site/accessibility.fr";
import { cookieConsentFr } from "./site/cookieConsent.fr";
import { legalPagesFr } from "./site/legalPages.fr";
import { nichePageFr } from "./site/nichePage.fr";
import { publicDemoFr } from "./site/publicDemo.fr";
import { publicPricingFr } from "./site/publicPricing.fr";
import { roiFr } from "./site/roi.fr";

export const siteEn = {
  publicDemo: publicDemoEn,
  roi: roiEn,
  nichePage: nichePageEn,
  legalPages: legalPagesEn,
  publicPricing: publicPricingEn,
  cookieConsent: cookieConsentEn,
  accessibility: accessibilityEn,
} as const;

export const siteIt: Translation<typeof siteEn> = {
  publicDemo: publicDemoIt,
  roi: roiIt,
  nichePage: nichePageIt,
  legalPages: legalPagesIt,
  publicPricing: publicPricingIt,
  cookieConsent: cookieConsentIt,
  accessibility: accessibilityIt,
};

export const siteEs: Translation<typeof siteEn> = {
  publicDemo: publicDemoEs,
  roi: roiEs,
  nichePage: nichePageEs,
  legalPages: legalPagesEs,
  publicPricing: publicPricingEs,
  cookieConsent: cookieConsentEs,
  accessibility: accessibilityEs,
};

export const siteRu: Translation<typeof siteEn> = {
  publicDemo: publicDemoRu,
  roi: roiRu,
  nichePage: nichePageRu,
  legalPages: legalPagesRu,
  publicPricing: publicPricingRu,
  cookieConsent: cookieConsentRu,
  accessibility: accessibilityRu,
};

export const siteFr: Translation<typeof siteEn> = {
  publicDemo: publicDemoFr,
  roi: roiFr,
  nichePage: nichePageFr,
  legalPages: legalPagesFr,
  publicPricing: publicPricingFr,
  cookieConsent: cookieConsentFr,
  accessibility: accessibilityFr,
};
