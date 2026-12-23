/** `reviewSettings.*` texts of Settings → Reviews, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { reviewSettingsEn } from "./reviewSettings.en";

export const reviewSettingsFr: Translation<typeof reviewSettingsEn> = {
  description: "Demandez aux clients comment s’est passée leur visite, invitez chacun à vous laisser un avis sur Google et consultez leurs réponses.",
  stats: {
    title: "30 derniers jours",
    description: "Les clients interrogés sur leur visite, et ce qu’ils ont répondu.",
    asked: "Interrogés",
    answered: "Ont répondu",
    answeredShare: "{percent} des personnes interrogées",
    average: "Note moyenne",
    averageValue: "{score} sur 5",
    noAverage: "Aucune note pour l’instant",
    opened: "Ont ouvert le lien d’avis",
    notTracked: "Non comptabilisé sur cette plateforme",
    scores: "Notes",
    scoreRow: { one: "{score} étoile : {count}", other: "{score} étoiles : {count}" },
    notAsked: "Non interrogés : {count}",
    notDelivered: "Non remis : {count}",
  },
  feedback: {
    title: "Avis après les visites",
    description:
      "Après une visite terminée, nous demandons au client de la noter de 1 à 5, sur la messagerie qu’il a utilisée et dans sa langue. La plateforme répond elle-même à la note : elle remercie le client et lui envoie votre lien d’avis.",
    toggle: "Demander aux clients comment s’est passée leur visite",
    turnedOff: "Les clients ne sont plus interrogés sur leur visite",
    delay: "Quand demander",
    delayHint: "À compter de la fin de la réservation.",
    delayMinutes: { one: "{count} minute après la visite", other: "{count} minutes après la visite" },
    delayHours: { one: "{count} heure après la visite", other: "{count} heures après la visite" },
    delayDays: { one: "{count} jour après la visite", other: "{count} jours après la visite" },
    template: "Nom du modèle WhatsApp",
    templateHint:
      "Pour les clients WhatsApp qui n’ont pas écrit depuis 24 heures : le modèle utilitaire approuvé sur votre numéro (lettres latines minuscules, chiffres et tirets bas).",
    templateInvalid: "Utilisez uniquement des lettres latines minuscules, des chiffres et des tirets bas.",
    readiness: {
      off: "Les demandes d’avis sont désactivées.",
      everywhere: "Les clients sont interrogés sur Telegram, WhatsApp, Messenger et Instagram ; les clients WhatsApp silencieux depuis un jour reçoivent votre modèle.",
      window: "Les clients sont interrogés dans les 24 heures suivant leur dernier message ; les clients WhatsApp silencieux depuis plus longtemps sont ignorés tant que le modèle n’est pas défini.",
    },
    whatsappMissing: "WhatsApp n’est pas connecté.",
    connectWhatsapp: "Connecter WhatsApp",
    rules:
      "Chaque visite fait l’objet d’une seule demande, et chaque client d’au plus une par jour. Les clients qui ont répondu STOP ne reçoivent aucune demande. Une note de 3 ou moins arrive aussi dans Boîte de réception → Une personne doit répondre, pour que quelqu’un prenne contact.",
  },
  link: {
    title: "Lien d’avis Google",
    description:
      "Toute personne qui répond reçoit ce lien avec les remerciements, quelle que soit sa note : n’inviter que les clients satisfaits est contraire aux règles de Google.",
    label: "Lien vers votre page d’avis Google",
    hint: "Dans Google Business Profile, choisissez « Demander des avis » et copiez le lien.",
    invalid: "Saisissez un lien complet commençant par https://",
    tracked: "Nous l’envoyons via l’adresse courte de la plateforme pour compter combien de clients l’ouvrent.",
    missing: "Sans lien, les clients sont seulement remerciés.",
  },
  template: {
    title: "Texte du modèle",
    description:
      "Créez dans Meta Business Manager un modèle WhatsApp utilitaire avec ce texte, avec une traduction par langue ; son seul paramètre est le nom de votre établissement. Les clients le reçoivent dans leur langue, ou en anglais s’il n’y a pas de traduction.",
    body: "Texte pour le modèle",
  },
  requests: {
    title: "Dernières demandes",
    description: "Les 20 dernières visites pour lesquelles nous avons demandé un avis, et ce que les clients ont répondu.",
    empty: "Aucune demande pour l’instant",
    emptyDescription: "Les clients sont interrogés après leurs visites une fois les avis activés.",
    customer: "Client",
    visitEnded: "Visite terminée {time}",
    rating: "Note de {score} sur 5",
    openedLink: "A ouvert le lien d’avis",
    openConversation: "Ouvrir la conversation",
    notAskedBecause: "Non interrogé : {reason}",
    statuses: {
      sent: "En attente de réponse",
      answered: "A répondu",
      skipped: "Non interrogé",
      failed: "Non remis",
    },
    skipReasons: {
      opted_out: "le client a répondu STOP",
      no_contact: "les coordonnées du client ont été effacées",
      no_channel: "aucune messagerie pour lui écrire",
      window_closed: "WhatsApp exige le modèle approuvé après 24 heures",
      already_asked: "déjà interrogé aujourd’hui",
      daily_limit: "la limite quotidienne de messages a été atteinte",
    },
  },
};
