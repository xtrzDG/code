/** `legalConsent.*` texts of the sign-in consent line and legal documents dialog, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { legalConsentEn } from "./legalConsent.en";

export const legalConsentEs: Translation<typeof legalConsentEn> = {
  line: "Al continuar, aceptas los {terms} y confirmas que leíste la {privacy}.",
  terms: "Términos del servicio",
  privacy: "Política de privacidad",
  cookies: "Declaración de cookies",
  documentUpcoming: "A partir del {date} se aplica una nueva versión.",
  otherLanguage: "Este texto todavía no está traducido a tu idioma; se muestra en {language}.",
  loading: "Cargando el texto…",
};
