/** `passkeys.*` texts of passkeys in Account → Security, at sign-in and step-up, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { passkeysEn } from "./passkeys.en";

export const passkeysFr: Translation<typeof passkeysEn> = {
  title: "Clés d’accès",
  description:
    "Confirmez votre identité avec votre empreinte digitale, votre visage ou le code PIN de votre appareil au lieu d’un code. Une clé d’accès ne fonctionne que sur ce site : elle ne peut donc pas être dérobée par hameçonnage.",
  recommended: "Le second facteur le plus sûr : ajoutez une clé d’accès sur chaque appareil que vous utilisez.",
  unavailable:
    "Les clés d’accès ne sont pas disponibles pour le moment. Utilisez l’application d’authentification ci-dessous.",
  unsupported:
    "Ce navigateur ne prend pas en charge les clés d’accès. Ouvrez votre espace dans un autre navigateur ou utilisez l’application d’authentification.",
  empty: "Aucune clé d’accès pour l’instant.",
  add: "Ajouter une clé d’accès",
  adding: "En attente de votre appareil…",
  added: "Clé d’accès ajoutée",
  addedOn: "Ajoutée le {date}",
  lastUsed: "Dernière utilisation : {date}",
  neverUsed: "Pas encore utilisée",
  synced: "Synchronisée sur vos appareils",
  suspended:
    "Refusée : une copie de cette clé d’accès est peut-être utilisée. Supprimez-la et ajoutez-la à nouveau.",
  name: "Nom",
  rename: "Renommer",
  renameLabel: "Renommer {name}",
  renameTitle: "Renommer la clé d’accès",
  renameHint: "Par exemple, l’appareil ou le gestionnaire de mots de passe qui la conserve.",
  renamed: "Clé d’accès renommée",
  save: "Enregistrer",
  remove: "Supprimer",
  removeLabel: "Supprimer {name}",
  removeTitle: "Supprimer cette clé d’accès ?",
  removeDescription:
    "Vous ne pourrez plus vous connecter avec elle. Supprimez-la aussi de l’appareil.",
  removed: "Clé d’accès supprimée",
  signIn: {
    use: "Utiliser une clé d’accès",
    waiting: "En attente de votre clé d’accès…",
    description: "Confirmez avec la clé d’accès de cet appareil ou de votre téléphone.",
    useCode: "Utiliser plutôt un code",
    usePasskey: "Utiliser plutôt une clé d’accès",
    unsupported:
      "Ce navigateur ne prend pas en charge les clés d’accès, et votre compte n’a pas de code pour se connecter autrement. Ouvrez votre espace dans un navigateur qui prend en charge les clés d’accès.",
    noWay:
      "Impossible de terminer la connexion ici : votre compte n’a aucune clé d’accès utilisable maintenant ni aucun code de récupération restant. Demandez au support de la plateforme de vous aider à retrouver l’accès.",
  },
  enrollment: {
    description:
      "Les administrateurs se connectent avec un second facteur. La clé d’accès est le plus sûr : ajoutez-en une maintenant, ou configurez une application d’authentification.",
    add: "Ajouter une clé d’accès",
    useApp: "Configurer plutôt une application d’authentification",
    passkeyRequired:
      "Les administrateurs de la plateforme se connectent avec une clé d’accès, qui ne peut pas être dérobée par hameçonnage : ajoutez-en une maintenant sur cet appareil ou sur votre téléphone.",
    passkeyOnly:
      "Les administrateurs de la plateforme protègent leur compte avec une clé d’accès, et ce navigateur ne peut pas en créer. Ouvrez votre espace dans un navigateur qui prend en charge les clés d’accès.",
  },
  stepUp: {
    use: "Confirmer avec une clé d’accès",
    description:
      "Confirmez avec la clé d’accès de cet appareil ou de votre téléphone. Rien n’est envoyé.",
    orCode: "ou saisissez un code",
  },
  errors: {
    cancelled: "La demande de clé d’accès a été annulée ou a expiré. Réessayez.",
    alreadyAdded: "Cet appareil conserve déjà une clé d’accès pour votre compte.",
    wrongSite:
      "Les clés d’accès ne fonctionnent qu’à l’adresse habituelle de votre espace. Ouvrez-le à cette adresse et réessayez.",
    unsupported:
      "Ce navigateur ne prend pas en charge les clés d’accès. Essayez un autre navigateur ou utilisez un code.",
    rejected: "La clé d’accès n’a pas pu être confirmée. Réessayez.",
    suspended:
      "Cette clé d’accès a été refusée : une copie est peut-être utilisée. Connectez-vous autrement, puis supprimez-la.",
    unavailable: "Les clés d’accès ne sont pas disponibles ici. Utilisez plutôt un code.",
    adminPasskeyOnly:
      "Les administrateurs de la plateforme se connectent avec leur clé d’accès, pas avec l’application d’authentification. Utilisez la clé d’accès, ou un code de récupération si vous l’avez perdue.",
  },
};
