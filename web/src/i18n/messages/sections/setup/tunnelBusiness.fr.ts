/** `tunnelBusiness.*` texts of the tunnel's first two steps, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { tunnelBusinessEn } from "./tunnelBusiness.en";

export const tunnelBusinessFr: Translation<typeof tunnelBusinessEn> = {
  first: {
    title: "Testez votre première prestation",
    description: "Ajoutez une prestation et son prix. Votre assistant répondra ici à la question d’un client lors d’un essai privé.",
    choose: "Choisissez votre secteur",
    service: "Nom de la prestation",
    invalidPrice: "Saisissez un prix dans la devise indiquée.",
    loadError: "Impossible de charger les options de l’entreprise.",
    retry: "Impossible de terminer l’essai. Réessayez pour reprendre à la dernière étape enregistrée.",
    try: "Enregistrer et essayer",
    question: "Combien coûte la prestation \"{service}\" ?",
    temporaryName: "Mon entreprise",
    checklist: "Terminer la configuration",
    full: "Ouvrir la configuration complète",
    details: "Vérifier les informations de l’entreprise",
    call: "Appelez-moi",
    calling: "Appel de test demandé",
  },
  business: {
    title: "Comment s’appelle votre établissement ?",
    text: "Nous allons créer un assistant qui répond à vos clients à votre place, jour et nuit.",
    name: "Nom de l’établissement",
    namePlaceholder: "Par exemple, Chez Marco",
    kindTitle: "Quelle est votre activité ?",
    kindHint: "Choisissez la plus proche. Elle détermine ce que votre assistant demande, réserve et sait.",
    kindFixed: "Vous l’avez choisie à la création de l’assistant ; elle ne peut pas être modifiée.",
    legalReview: "Les établissements de ce type passent une brève vérification juridique avant la mise en ligne de l’assistant.",
    detailsTitle: "Encore une chose que les clients demandent toujours",
    errors: {
      name: "Indiquez le nom de votre établissement.",
      kind: "Choisissez l’activité de votre établissement.",
    },
  },
  place: {
    title: "Où vous trouvez-vous ?",
    text: "Votre pays détermine la devise, le fuseau horaire et les langues de vos clients. Nous avons rempli ce que nous pouvions.",
    country: "Pays",
    countryHint: "Prix en {currency}",
    countryFixed: "Le pays ne peut plus être modifié une fois l’assistant créé.",
    city: "Ville",
    cityPlaceholder: "Par exemple, Lyon",
    address: "Adresse",
    addressPlaceholder: "Numéro et rue",
    addressHint: "L’assistant explique aux clients comment vous trouver.",
    addressOptional: "facultatif",
    languages: "Langues dans lesquelles vos clients écrivent",
    languagesHint: "L’assistant répond à chaque client dans sa langue, parmi celles-ci.",
    defaultLanguage: "Premier message d’accueil en",
    timezone: "Fuseau horaire",
    creating: "Création de votre assistant…",
    errors: {
      country: "Choisissez votre pays.",
      city: "Indiquez votre ville : elle dit aux clients et à l’assistant où vous vous trouvez.",
      languages: "Choisissez au moins une langue.",
      address: "Indiquez votre adresse : vos clients en ont besoin pour vous trouver.",
      restricted: "Impossible de créer un établissement dans ce pays.",
    },
  },
};
