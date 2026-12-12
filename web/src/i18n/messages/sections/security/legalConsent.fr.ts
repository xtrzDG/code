/** `legalConsent.*` texts of the sign-in consent line and legal documents dialog, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { legalConsentEn } from "./legalConsent.en";

export const legalConsentFr: Translation<typeof legalConsentEn> = {
  line: "En continuant, vous acceptez les {terms} et confirmez avoir lu la {privacy}.",
  terms: "Conditions d’utilisation",
  privacy: "Politique de confidentialité",
  cookies: "Politique relative aux cookies",
  documentUpcoming: "À partir du {date}, une nouvelle version s’applique.",
  otherLanguage: "Ce texte n’est pas encore traduit dans votre langue ; il est affiché en {language}.",
  loading: "Chargement du texte…",
};
