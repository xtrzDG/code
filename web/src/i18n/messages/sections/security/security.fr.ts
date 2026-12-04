/** `security.*` texts of Account → Security and the team's two-factor requirement, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { securityEn } from "./security.en";

export const securityFr: Translation<typeof securityEn> = {
  title: "Sécurité",
  description: "Comment vous vous connectez à votre espace.",
  menu: "Sécurité",
  back: "Vers mes établissements",
  required: {
    business:
      "Cet établissement demande à toute son équipe de se connecter avec une application d’authentification. Configurez-en une ci-dessous, puis continuez.",
    admin:
      "Les pages d’administration demandent une connexion avec une application d’authentification. Configurez-en une ci-dessous, ou confirmez avec elle, puis continuez.",
    adminPasskey: "Les pages d’administration demandent une clé d’accès. Ajoutez-en une ci-dessous, puis continuez.",
    continue: "Continuer",
  },
  suggestion: {
    title: "Protégez votre établissement avec une seconde étape",
    body: "Votre espace contient les noms, numéros de téléphone et conversations de vos clients. Avec une seconde étape, un code de connexion volé ne suffit pas à l’ouvrir.",
    passkey: "Une clé d’accès : l’empreinte digitale, le visage ou le verrouillage d’écran de votre téléphone ou ordinateur.",
    app: "Ou une application d’authentification : un code à six chiffres après le code de connexion.",
    setUp: "Configurer maintenant",
    later: "Plus tard",
    reminder: "Nous vous le redemanderons à chaque connexion tant que vous n’aurez rien configuré.",
  },
  app: {
    title: "Application d’authentification",
    description:
      "Après le code de connexion, votre espace demande aussi un code issu d’une application sur votre téléphone. Quelqu’un qui obtient votre code de connexion ne peut toujours pas entrer.",
    on: "Activée",
    off: "Désactivée",
    pending: "Configuration inachevée",
    since: "Activée le {date}",
    lastUsed: "Dernier code : {date}",
    setUp: "Configurer",
    finishSetup: "Terminer la configuration",
    remove: "Désactiver",
    removeTitle: "Désactiver l’application d’authentification ?",
    removeDescription:
      "La connexion ne demandera de nouveau que le code de connexion, et vos codes de récupération cesseront de fonctionner.",
    removeAdmin:
      "En tant qu’administrateur de la plateforme, il vous sera demandé de la configurer de nouveau à la prochaine connexion.",
    removed: "L’application d’authentification est désactivée",
    adminRequired: "Les administrateurs de la plateforme se connectent toujours avec une application d’authentification.",
    turnedOn: "L’application d’authentification est activée",
  },
  codes: {
    title: "Codes de récupération",
    description:
      "En cas de téléphone ou de clé de sécurité perdu : chaque code remplace une fois votre second facteur.",
    left: {
      one: "Il reste {count} code inutilisé",
      other: "Il reste {count} codes inutilisés",
    },
    none: "Plus aucun code inutilisé. Générez-en de nouveaux.",
    renew: "Générer de nouveaux codes",
    renewTitle: "Générer de nouveaux codes de récupération ?",
    renewDescription: "Vos codes actuels cessent immédiatement de fonctionner.",
    renewing: "Préparation…",
  },
  session: {
    title: "Cette session",
    twoFactor: "Connecté avec un code de connexion et un second facteur.",
    oneFactor: "Connecté avec un code de connexion seulement.",
    upgrade: "Confirmer avec votre second facteur",
    upgraded: "Cette session compte désormais comme connectée avec deux facteurs",
  },
  team: {
    title: "Connexion en deux étapes pour l’équipe",
    description:
      "Toute personne qui ouvre cet établissement doit se connecter avec une application d’authentification en plus du code de connexion.",
    toggle: "Exiger une application d’authentification",
    on: "Obligatoire pour tous",
    off: "Non obligatoire",
    without: {
      one: "{count} personne n’a pas encore d’application d’authentification : elle ne pourra pas ouvrir l’établissement tant qu’elle n’en aura pas configuré une dans Compte → Sécurité.",
      other:
        "{count} personnes n’ont pas encore d’application d’authentification : elles ne pourront pas ouvrir l’établissement tant qu’elles n’en auront pas configuré une dans Compte → Sécurité.",
    },
    everyone: "Tout le monde a une application d’authentification.",
    ownFirst:
      "Connectez-vous d’abord avec votre propre application d’authentification : configurez-la ou confirmez avec elle dans Compte → Sécurité.",
    openSecurity: "Ouvrir la sécurité du compte",
    ownerOnly: "Seul un propriétaire peut modifier ce paramètre.",
    saved: "Enregistré",
  },
  recordings: {
    title: "Enregistrements des appels",
    description:
      "Les enregistrements contiennent la voix de vos appelants et ce qu’ils ont dit. Les propriétaires peuvent toujours les écouter ; le personnel seulement si vous l’autorisez ici.",
    toggle: "Le personnel peut écouter les enregistrements d’appels",
    on: "Les propriétaires et le personnel peuvent les écouter",
    off: "Seuls les propriétaires peuvent les écouter",
    saved: "Enregistré",
  },
};
