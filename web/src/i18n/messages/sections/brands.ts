/**
 * Texts of brands (/brands): a chain's locations under one brand, its
 * combined overview, its team and the answers its locations share.
 *
 * Top-level keys are namespaces. They are spread into the dictionaries of
 * every locale, so they must not clash with the namespaces of the other
 * dictionaries. The other languages are type-checked against `en`.
 */

import type { Translation } from "../../translate";
import { brandsIt } from "./brands/brands.it";
import { brandsEs } from "./brands/brands.es";
import { brandsRu } from "./brands/brands.ru";
import { brandsFr } from "./brands/brands.fr";
import { brandsEn } from "./brands/brands.en";

export const brandsSectionEn = { brands: brandsEn } as const;

export const brandsSectionIt: Translation<typeof brandsSectionEn> = { brands: brandsIt };

export const brandsSectionEs: Translation<typeof brandsSectionEn> = { brands: brandsEs };

export const brandsSectionRu: Translation<typeof brandsSectionEn> = { brands: brandsRu };

export const brandsSectionFr: Translation<typeof brandsSectionEn> = { brands: brandsFr };
