/** `legalPages.*` texts of the public legal and contact pages, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { legalPagesEn } from "./legalPages.en";

export const legalPagesFr: Translation<typeof legalPagesEn> = {
  nav: {
    terms: "Conditions d’utilisation",
    privacy: "Politique de confidentialité",
    dpa: "Accord de traitement des données",
    security: "Sécurité",
    contact: "Nous contacter",
  },
  descriptions: {
    terms: "Les conditions auxquelles les établissements utilisent la plateforme d’assistants IA : le service, le paiement, l’essai, la responsabilité et la fin du contrat.",
    privacy: "Quelles données personnelles la plateforme traite sur les propriétaires d’établissement et leur équipe, pourquoi, pendant combien de temps, et comment exercer vos droits.",
    dpa: "L’accord de traitement des données que chaque établissement accepte avant sa mise en ligne : comment les données des clients sont traitées pour son compte, et par quels sous-traitants ultérieurs.",
    security: "Comment la plateforme protège les données : chiffrement, contrôle des accès, sauvegardes, surveillance, et comment signaler une vulnérabilité.",
    contact: "Qui fournit la plateforme d’assistants IA et comment joindre une personne : canaux de support et coordonnées de l’exploitant.",
  },
  footerLabel: "Mentions légales et contact",
  draftTitle: "Projet",
  draftText: "Ce texte n’a pas encore été relu par un avocat, et les champs entre crochets restent à compléter. Il est publié pour que vous puissiez lire ce que le service proposera ; il n’est pas encore en vigueur dans sa rédaction actuelle.",
  document: {
    upcoming: "Une nouvelle version entre en vigueur le {date} ; elle est déjà publiée.",
    otherLanguage: "Ce texte n’est pas encore disponible dans votre langue ; il s’affiche en {language}.",
    // A translated text: the English one binds (the DPA is accepted in English).
    translation: {
      title: "Traduction de courtoisie",
      text: "Cette traduction est fournie à titre de simple commodité. Seule la version anglaise fait foi et prévaut en cas de divergence.",
      englishLink: "Lire la version anglaise",
      showEnglish: "Afficher la version anglaise",
      showTranslation: "Afficher la traduction",
    },
  },
  unavailable: "Impossible de charger le texte pour le moment. Veuillez réessayer plus tard.",
  dpaLead: "Chaque établissement de la plateforme accepte cet accord dans son espace avant sa mise en ligne ; il précise comment les données des clients sont traitées pour le compte de l’établissement.",
  related: "Autres documents",
  contactTitle: "Nous contacter",
  contactLead: "Qui fournit le service et comment joindre une personne.",
  // The operator line of every public page's footer and the top of the Terms and the Privacy Policy
  // ({name}, {id}, {address}: the registry's wording, never translated; src/lib/publicSite/operator.ts).
  operatorNotice: {
    title: "Exploitant du service",
    operatedBy: "{app} est exploité par l’entrepreneur individuel {name} (Géorgie), ID {id}.",
    address: "Adresse légale : {address}.",
    contact: "Contact :",
    stripePayers:
      "Les clients qui paient via Stripe (les États-Unis, l’Union européenne et Israël) contractent avec {name} en tant qu’entrepreneur individuel (sole proprietor) aux États-Unis, qui reçoit leurs paiements et émet leurs factures.",
  },
  operatorTitle: "Exploitant",
  legalName: "Raison sociale",
  address: "Adresse",
  taxId: "Numéro fiscal",
  country: "Pays",
  email: "Adresse e-mail",
  operatorMissing: "L’adresse et les données d’immatriculation de l’exploitant seront publiées ici avant l’ouverture du service aux clients.",
  supportTitle: "Écrivez-nous",
  supportWhatsApp: "WhatsApp",
  supportTelegram: "Telegram",
  supportEmail: "Par e-mail",
  supportMissing: "Les coordonnées du support apparaîtront ici avant l’ouverture du service aux clients.",
  securityReportTitle: "Vous avez trouvé une vulnérabilité ?",
  securityReportText: "Merci de nous la signaler en privé ; la marche à suivre figure dans notre security.txt.",
  securityReportLink: "Ouvrir les règles pour les chercheurs en sécurité",
};
