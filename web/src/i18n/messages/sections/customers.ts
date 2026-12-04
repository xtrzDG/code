/**
 * Texts of the Customers section and the command palette: the customer
 * list and one customer's page, saved segments, the standing line over a
 * conversation, and the palette (Cmd/Ctrl+K) that finds pages, customers,
 * conversations and bookings.
 *
 * Top-level keys are namespaces. They are spread into the dictionaries of
 * every locale, so they must not clash with the namespaces of the other
 * dictionaries. The other languages are type-checked against `en`.
 *
 * Each namespace lives in its own file per language under `./customers/`;
 * this file composes them.
 */

import type { Translation } from "../../translate";
import { customersEn } from "./customers/customers.en";
import { paletteEn } from "./customers/palette.en";
import { segmentsEn } from "./customers/segments.en";
import { customersIt } from "./customers/customers.it";
import { paletteIt } from "./customers/palette.it";
import { segmentsIt } from "./customers/segments.it";
import { customersEs } from "./customers/customers.es";
import { paletteEs } from "./customers/palette.es";
import { segmentsEs } from "./customers/segments.es";
import { customersRu } from "./customers/customers.ru";
import { paletteRu } from "./customers/palette.ru";
import { segmentsRu } from "./customers/segments.ru";
import { customersFr } from "./customers/customers.fr";
import { paletteFr } from "./customers/palette.fr";
import { segmentsFr } from "./customers/segments.fr";

export const customersSectionEn = {
  customers: customersEn,
  segments: segmentsEn,
  palette: paletteEn,
} as const;

export const customersSectionIt: Translation<typeof customersSectionEn> = {
  customers: customersIt,
  segments: segmentsIt,
  palette: paletteIt,
};

export const customersSectionEs: Translation<typeof customersSectionEn> = {
  customers: customersEs,
  segments: segmentsEs,
  palette: paletteEs,
};

export const customersSectionRu: Translation<typeof customersSectionEn> = {
  customers: customersRu,
  segments: segmentsRu,
  palette: paletteRu,
};

export const customersSectionFr: Translation<typeof customersSectionEn> = {
  customers: customersFr,
  segments: segmentsFr,
  palette: paletteFr,
};
