/**
 * Legal texts in other languages are courtesy translations: the English
 * text is the one that binds and prevails in case of any difference, and
 * it is the one an owner accepts (the DPA's acceptance names its version,
 * whose English file is the agreement). A page or dialog that shows a
 * translation says so at the top and links the English text.
 */

/** The language of the legally binding text of every legal document. */
export const BINDING_LEGAL_LANGUAGE = "en";

/** Whether a legal text served in `language` ("it", "es-419", "en-GB") is a courtesy translation. */
export function isCourtesyTranslation(language: string): boolean {
  const base = language.trim().toLowerCase().split(/[-_]/)[0] ?? "";
  return base !== "" && base !== BINDING_LEGAL_LANGUAGE;
}
