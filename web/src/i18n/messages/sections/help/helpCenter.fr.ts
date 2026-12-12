/** `helpCenter.*` texts of the help center and the support panel, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { helpCenterEn } from "./helpCenter.en";

export const helpCenterFr: Translation<typeof helpCenterEn> = {
  title: "Aide",
  description: "De courts guides pour chaque partie de votre espace.",
  searchFieldLabel: "Rechercher dans l’aide",
  searchPlaceholder: "Telegram, réservation, facture…",
  search: "Rechercher",
  clearSearch: "Effacer la recherche",
  results: {
    one: "{count} article trouvé",
    other: "{count} articles trouvés",
  },
  noResults: "Aucun résultat pour « {query} ». Essayez un autre mot.",
  topics: {
    getting_started: "Premiers pas",
    channels: "Canaux",
    daily_work: "Au quotidien",
    account: "Compte et facturation",
  },
  allArticles: "Tous les articles",
  related: "À lire ensuite",
  otherLanguage: "Cet article n’est pas encore traduit : il s’affiche donc en {language}.",
  pageHelp: "Aide sur cette page",
  drawerTitle: "Aide",
  openInCenter: "Ouvrir dans le centre d’aide",
  back: "Retour",
  stillStuck: "Toujours bloqué ?",
  stillStuckLead: "Écrivez-nous : une personne de l’équipe vous répond.",
  noSupportLead: "Consultez l’état de la plateforme : quand quelque chose ne fonctionne pour personne, l’équipe est déjà dessus.",
  tipsAgain: "Réafficher les astuces",
  tipsShown: "Les astuces s’afficheront de nouveau sur les pages Boîte de réception, Assistant et Canaux.",
  opensInNewTab: "s’ouvre dans un nouvel onglet",
  support: {
    title: "Aide et support",
    center: "Centre d’aide",
    whatsNew: "Nouveautés",
    unread: {
      one: "{count} nouveauté",
      other: "{count} nouveautés",
    },
    status: "État de la plateforme",
    contact: "Écrire au support",
    whatsapp: "WhatsApp",
    telegram: "Telegram",
    email: "Par e-mail",
  },
};
