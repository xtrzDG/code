/** `widgetSites.*` texts of Channels → Website chat → the websites allowed to show the chat, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { widgetSitesEn } from "./widgetSites.en";

export const widgetSitesFr: Translation<typeof widgetSitesEn> = {
  title: "Sites autorisés à afficher le chat",
  description:
    "Le code du chat fonctionne sur n’importe quel site où il est collé. Listez vos propres sites et le chat ne fonctionnera que là : personne ne pourra faire tourner votre assistant, ni votre formule, à partir d’une copie du code.",
  anySite: "N’importe quel site",
  sites: { one: "{count} site", other: "{count} sites" },
  listLabel: "Sites autorisés",
  empty: "Pas encore de liste : le chat fonctionne sur n’importe quel site.",
  addFieldLabel: "Adresse du site",
  addHint: "Comme dans la barre d’adresse du navigateur. L’adresse en www. et le http ou https comptent comme le même site.",
  placeholder: "https://bistrot-lyon.fr",
  add: "Ajouter",
  remove: "Supprimer {site}",
  invalid: "Ce n’est pas une adresse de site. Saisissez-la comme dans la barre d’adresse du navigateur, par exemple bistrot-lyon.fr.",
  duplicate: "Ce site figure déjà dans la liste.",
  full: { one: "La liste peut contenir jusqu’à {count} site.", other: "La liste peut contenir jusqu’à {count} sites." },
  alwaysAllowed: "Votre page de chat et l’aperçu dans votre espace fonctionnent toujours.",
  ownerOnly: "Seul un propriétaire peut modifier cette liste.",
  save: "Enregistrer la liste",
  saving: "Enregistrement…",
  unsaved: "Non enregistré",
  savedToast: "Liste des sites enregistrée",
  clearedToast: "Le chat fonctionne de nouveau sur n’importe quel site",
};
