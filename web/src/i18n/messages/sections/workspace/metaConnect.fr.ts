/** `metaConnect.*` texts of "Continue with Facebook" for WhatsApp, Instagram and Messenger, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { metaConnectEn } from "./metaConnect.en";

export const metaConnectFr: Translation<typeof metaConnectEn> = {
  testMessage: "Envoyer un message de test",
  testHint: "Envoyez le message depuis votre WhatsApp et vérifiez la réponse dans la même discussion.",
  testMissingNumber: "Reconnectez WhatsApp pour obtenir le numéro public à tester.",
  continue: "Continuer avec Facebook",
  intro: {
    whatsapp:
      "Connectez-vous avec Facebook, puis choisissez ou créez votre compte WhatsApp Business et votre numéro dans la fenêtre de Facebook. Nous connectons le numéro nous-mêmes.",
    instagram:
      "Connectez-vous avec Facebook et choisissez la page à laquelle votre compte professionnel Instagram est relié. Nous le connectons nous-mêmes.",
    messenger: "Connectez-vous avec Facebook et choisissez la page dont l’assistant répondra aux chats Messenger.",
  },
  orManual: "Vous avez déjà les identifiants et la clé ? Vous pouvez toujours les saisir vous-même.",
  preparing: "Préparation de Facebook…",
  starting: "Démarrage…",
  openWindow: "Ouvrir la fenêtre de Facebook",
  openHint: "Votre navigateur nous a demandé d’attendre un clic : la connexion Facebook s’ouvre dans une nouvelle fenêtre.",
  waiting: "Terminez dans la fenêtre de Facebook. Cette fenêtre attend que vous ayez terminé.",
  finishing: "Connexion…",
  notices: {
    cancelled: "La fenêtre de Facebook s’est fermée avant la fin. Réessayez quand vous le souhaitez.",
    failed: "Facebook n’a pas pu terminer l’inscription. Réessayez, ou saisissez les informations manuellement.",
    unavailable:
      "La connexion Facebook ne s’est pas chargée (un bloqueur de publicités ou de pistage peut l’empêcher). Réessayez plus tard, ou saisissez les informations manuellement.",
  },
  pages: {
    title: "Choisissez une page",
    hint: "Les pages que vous gérez sur Facebook.",
    instagramHint: "Seule une page reliée à un compte professionnel Instagram peut connecter Instagram.",
    none: "Facebook n’affiche aucune page que vous gérez. Recommencez et cochez la page de votre établissement dans la fenêtre de Facebook.",
    instagram: "Instagram : @{username}",
    instagramNoName: "Compte Instagram relié",
    noInstagram: "Aucun compte Instagram relié",
    connect: "Connecter cette page",
    connecting: "Connexion…",
  },
  refusals: {
    meta_link_expired: "Cette connexion Facebook a expiré. Recommencez.",
    meta_not_configured: "La connexion Facebook n’est pas disponible pour le moment. Saisissez les informations manuellement.",
    meta_permission_missing:
      "Facebook n’a pas accordé toutes les autorisations nécessaires. Recommencez en laissant toutes les cases cochées.",
    whatsapp_account_missing:
      "Facebook n’a renvoyé aucun compte WhatsApp Business. Recommencez et choisissez-en ou créez-en un.",
    whatsapp_number_missing: "Ce compte WhatsApp Business n’a pas encore de numéro de téléphone. Ajoutez-en un dans la fenêtre de Facebook.",
    whatsapp_pin_mismatch:
      "Ce numéro a une validation en deux étapes avec un autre code PIN. Désactivez-la dans WhatsApp Manager, puis réessayez.",
    meta_page_not_found: "Facebook n’a pas donné accès à cette page. Recommencez et cochez-la dans la fenêtre de Facebook.",
    instagram_account_missing:
      "Aucun compte professionnel Instagram n’est relié à cette page. Reliez-en un dans les paramètres d’Instagram, ou choisissez une autre page.",
  },
  commentReplies: {
    title: "Réponses aux commentaires",
    toggle: "Répondre en message privé aux commentaires contenant un mot-clé",
    description:
      "Quand quelqu’un écrit l’un de vos mots-clés en commentaire sous une publication, l’assistant lui envoie un message privé. Au plus un par jour et par personne, et 60 par heure.",
    summaryOn: "Activées pour : {keywords}",
    summaryOff: "Désactivées",
    keywords: "Mots-clés",
    keywordsHint: "Un mot ou une courte expression ; appuyez sur Entrée après chacun. Jusqu’à 20.",
    keywordInput: "Nouveau mot-clé",
    addKeyword: "Ajouter",
    removeKeyword: "Supprimer « {keyword} »",
    replyText: "Message privé",
    replyHint: "Jusqu’à 1000 caractères. Le client peut y répondre, et l’assistant poursuit la conversation.",
    save: "Enregistrer",
    saving: "Enregistrement…",
    savedToast: "Les réponses aux commentaires sont enregistrées",
    errors: {
      keywordsMissing: "Ajoutez au moins un mot-clé",
      replyMissing: "Écrivez le message",
      keyword: "Jusqu’à 50 caractères, sur une seule ligne",
      tooMany: "Jusqu’à 20 mots-clés",
    },
  },
  tunnel: {
    title: "WhatsApp, Instagram et Messenger",
    text: "Connectez-les maintenant avec votre compte Facebook, ou plus tard sur la page Canaux.",
    connect: "Connecter {channel}",
    connected: "Connecté",
  },
};
