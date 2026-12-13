import type { Messages } from "../translate";
import { documentsFr } from "./sections/documents/fr";
import { insightsFr } from "./sections/insights";
import { contentFr } from "./sections/content";
import { workspaceFr } from "./sections/workspace";
import { shellFr } from "./sections/shell";
import { setupFlowFr } from "./sections/setup";
import { assistantFlowFr } from "./sections/assistant";
import { securityFlowFr } from "./sections/security";
import { helpFr } from "./sections/help";
import { siteFr } from "./sections/site";
import { customersSectionFr } from "./sections/customers";
import { brandsSectionFr } from "./sections/brands";
import { referralsSectionFr } from "./sections/referrals";
import { growthSectionFr } from "./sections/growth";
import { nichesSectionFr } from "./sections/niches";
import { onboardingFr } from "./onboarding/fr";
import { landingFr } from "./landing/fr";

/**
 * French texts ("vous" for the owner): a draft awaiting a native speaker's
 * review (config.ts, NEEDS_REVIEW_LOCALES). Keys as in en.ts.
 */
export const fr: Messages = {
  common: {
    appName: "Assistant Workshop",
    tagline: "Votre assistant IA de premier contact",
    save: "Enregistrer",
    saving: "Enregistrement…",
    saved: "Enregistré",
    cancel: "Annuler",
    close: "Fermer",
    retry: "Réessayer",
    loading: "Chargement…",
    edit: "Modifier",
    delete: "Supprimer",
    done: "Terminé",
    yes: "Oui",
    no: "Non",
    optional: "facultatif",
    select: "Choisir…",
    search: "Rechercher",
    requestId: "ID de la requête : {id}",
    typeToConfirm: "Saisissez {text} pour confirmer",
    undo: "Annuler",
    deliveryProblem: "L’envoi n’a pas abouti. Si cela se reproduit, contactez le support.",
  },
  language: {
    label: "Langue de l’interface",
  },
  theme: {
    label: "Thème",
    dark: "Sombre",
    light: "Clair",
    system: "Système",
  },
  nav: {
    mainNavigation: "Navigation principale",
    skipToContent: "Aller au contenu",
    allBusinesses: "Tous les établissements",
    bookings: "Réservations",
    knowledge: "Connaissances",
    channels: "Canaux",
    admin: "Plateforme",
  },
  shell: {
    switchBusiness: "Changer d’établissement",
    signedInAs: "Connecté en tant que {name}",
    signOut: "Se déconnecter",
    signingOut: "Déconnexion…",
    platformAdmin: "Administration de la plateforme",
  },
  auth: {
    aboutLink: "Ce que fait l’assistant →",
    title: "Se connecter",
    subtitle: "Saisissez votre numéro de téléphone ou votre e-mail et nous vous enverrons un code. Première visite ? Le compte est créé automatiquement.",
    methodLabel: "Se connecter avec",
    methodPhone: "Téléphone",
    methodEmail: "E-mail",
    country: "Pays",
    phone: "Numéro de téléphone",
    phoneWithCountry: "Choisissez un pays ou saisissez le numéro complet avec son indicatif international.",
    phonePlaceholder: "Numéro sans l’indicatif du pays",
    phoneHint: "Tous les formats conviennent : avec ou sans +{code}.",
    email: "Adresse e-mail",
    emailPlaceholder: "vous@exemple.fr",
    sendCode: "Recevoir un code",
    sendingCode: "Envoi…",
    codeTitle: "Saisissez le code",
    codeSentTo: {
      email: "Nous avons envoyé un code à 6 chiffres à {destination} par e-mail.",
      sms: "Nous avons envoyé un code à 6 chiffres à {destination} par SMS.",
      whatsapp: "Nous avons envoyé un code à 6 chiffres à {destination} sur WhatsApp.",
      telegram: "Nous avons envoyé un code à 6 chiffres à {destination} sur Telegram.",
    },
    code: "Code reçu",
    codeHint: "Le code est valable {minutes} min.",
    verify: "Se connecter",
    verifying: "Vérification…",
    resendIn: "Vous pourrez demander un nouveau code dans {seconds} s",
    resend: "Envoyer un nouveau code",
    codeResent: "Un nouveau code est en route",
    sendByChannelInstead: "Pas de code ? Recevoir par {channel}",
    changeDestination: "Utiliser un autre numéro ou e-mail",
    sessionExpired: "Votre session a expiré. Veuillez vous reconnecter.",
    countryUnavailable: "non disponible",
    botCheck: {
      title: "Encore une étape",
      hint: "Une dernière vérification anti-robot, et nous vous enverrons le code tout de suite.",
      failed: "La vérification a échoué. Réessayez.",
      unavailable: "La vérification n’a pas pu se charger. Vérifiez la connexion ou désactivez les bloqueurs de contenu, puis rechargez la page.",
    },
    deliveryChannels: {
      sms: "SMS",
      whatsapp: "WhatsApp",
      telegram: "Telegram",
      email: "e-mail",
    },
    errors: {
      phoneRequired: "Saisissez votre numéro de téléphone",
      phoneInvalid: "Ce numéro de téléphone ne semble pas valide",
      emailInvalid: "Saisissez une adresse e-mail valide",
      codeInvalid: "Saisissez les 6 chiffres du message",
      wrongCode: "Le code est erroné ou a expiré. Vérifiez-le ou demandez-en un nouveau.",
      tooManyAttempts: "Trop de tentatives. Patientez un peu et demandez un nouveau code.",
      resendTooSoon: "Un code vient d’être envoyé. Attendez 30 secondes avant d’en demander un autre.",
      countryRestricted: "L’inscription n’est pas disponible dans ce pays. Vous pouvez vous connecter par e-mail.",
      cannotReceive: "Ce numéro ne peut pas recevoir de codes. Utilisez un numéro de mobile ou connectez-vous par e-mail.",
    },
  },
  businesses: {
    title: "Vos établissements",
    subtitle: "Chaque établissement a son propre assistant, sa fiche et ses canaux.",
    emptyTitle: "Aucun établissement pour l’instant",
    emptyDescription: "Créez votre premier établissement : choisissez un secteur et un pays, nous nous occupons du reste.",
    name: "Nom de l’établissement",
    role: {
      owner: "Propriétaire",
      staff: "Personnel",
      agency: "Agence",
    },
    status: {
      onboarding: "Fiche en cours",
      testing: "En configuration",
      live: "En ligne",
      paused: "En pause",
    },
  },
  pages: {
    bookings: { description: "Les réservations et leur statut ; ajoutez-en une à la main." },
    knowledge: { description: "Menu, prestations, prix et réponses ; les questions des clients restées sans réponse." },
    channels: { description: "Messageries, renvoi d’appel et chat du site." },
    billing: { description: "Formule, consommation du forfait, factures et paiement." },
    admin: { title: "Plateforme", description: "Tous les clients, leur santé, leur consommation et leur marge." },
  },
  ...onboardingFr,
  ...landingFr,
  errors: {
    title: "Une erreur s’est produite",
    description: "Réessayez. Si cela se reproduit, envoyez-nous l’ID de la requête.",
    notFoundTitle: "Page introuvable",
    notFoundDescription: "La page n’existe pas ou vous n’y avez pas accès.",
    backHome: "Vers mes établissements",
    twoFactorRequired:
      "L’un de vos établissements exige que son équipe se connecte avec une application d’authentification. Configurez-en une dans Compte → Sécurité, reconnectez-vous, puis réessayez.",
    platformBrake: {
      paused:
        "La plateforme a temporairement suspendu l’IA de tous les assistants. Rien n’a été lancé ; réessayez plus tard.",
      budgetStop:
        "La plateforme a arrêté l’IA de tous les assistants jusqu’à la fin de la journée. Rien n’a été lancé ; réessayez plus tard.",
      held: "La plateforme met temporairement en attente l’IA de tous les assistants. Réessayez plus tard.",
    },
    codes: {
      not_found: "Introuvable, ou vous n’y avez pas accès.",
      validation_failed: "Vérifiez les données saisies.",
      conflict: "Cela entre en conflit avec l’état actuel. Actualisez la page et réessayez.",
      authentication_required: "Veuillez vous reconnecter.",
      access_denied: "Vous n’avez pas l’autorisation pour cette action.",
      rate_limited: "Trop de tentatives. Patientez un peu et réessayez.",
      payload_too_large: "C’est trop volumineux pour être envoyé. Choisissez un fichier plus petit ou raccourcissez le texte.",
      external_service_error: "Un service externe ne répond pas. Réessayez dans une minute.",
      internal_error: "Erreur du serveur. Nous sommes déjà au courant.",
      backend_unavailable: "Le serveur est injoignable. Vérifiez la connexion et réessayez.",
      network_error: "Pas de connexion. Vérifiez votre accès à internet et réessayez.",
      forbidden_origin: "La requête a été bloquée pour des raisons de sécurité. Rechargez la page.",
      unknown_error: "Une erreur s’est produite. Réessayez.",
    },
  },
  validation: {
    required: "Remplissez ce champ",
    url: "Saisissez un lien complet commençant par https://",
    number: "Saisissez un nombre",
    positive: "Saisissez un nombre supérieur à zéro",
    wholeNumber: "Saisissez un nombre entier",
    durationRange: "Saisissez entre 5 et 720 minutes",
    time: "Saisissez l’heure au format HH:MM",
    tooLong: "Le texte est trop long",
    hoursOverlap: "Les plages horaires de ce jour se chevauchent",
  },
  ...insightsFr,
  ...contentFr,
  ...workspaceFr,
  ...shellFr,
  ...setupFlowFr,
  ...assistantFlowFr,
  ...securityFlowFr,
  ...documentsFr,
  ...helpFr,
  ...siteFr,
  ...customersSectionFr,
  ...referralsSectionFr,
  ...brandsSectionFr,
  ...growthSectionFr,
  ...nichesSectionFr,
};
