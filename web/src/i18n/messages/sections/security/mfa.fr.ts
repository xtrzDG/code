/** `mfa.*` texts of two-factor sign-in, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { mfaEn } from "./mfa.en";

export const mfaFr: Translation<typeof mfaEn> = {
  secondStep: {
    title: "Connexion en deux étapes",
    description:
      "Ouvrez votre application d’authentification et saisissez le code à 6 chiffres qu’elle affiche pour Assistant Workshop.",
    code: "Code de l’application",
    recoveryDescription:
      "Saisissez l’un des codes de récupération que vous avez conservés. Chaque code ne fonctionne qu’une fois.",
    recoveryCode: "Code de récupération",
    recoveryHint: "12 lettres et chiffres, par exemple {example}",
    useRecovery: "Utiliser plutôt un code de récupération",
    useApp: "Utiliser l’application d’authentification",
    verify: "Se connecter",
    verifying: "Vérification…",
    startOver: "Se reconnecter",
  },
  enrollment: {
    title: "Configurer la connexion en deux étapes",
    description:
      "Les administrateurs de la plateforme se connectent aussi avec un code issu d’une application d’authentification. Configurez-la maintenant : cela prend une minute, et les prochaines connexions ne demanderont que le code.",
    start: "Configurer maintenant",
    starting: "Préparation…",
  },
  setup: {
    title: "Configurer une application d’authentification",
    stepInstall:
      "Installez une application d’authentification sur votre téléphone : Google Authenticator, Microsoft Authenticator, 1Password ou une autre.",
    stepScan: "Scannez ce code QR avec l’application, ou saisissez la clé.",
    stepCode: "Saisissez le code à 6 chiffres affiché par l’application.",
    qrLabel: "Code QR pour l’application d’authentification",
    key: "Clé",
    copyKey: "Copier la clé",
    code: "Code de l’application",
    confirm: "Activer",
    confirming: "Activation…",
  },
  recovery: {
    title: "Conservez vos codes de récupération",
    description:
      "Si vous perdez votre téléphone, connectez-vous avec l’un de ces codes au lieu de l’application. Chaque code ne fonctionne qu’une fois. Ils ne s’affichent que maintenant : gardez-les dans un gestionnaire de mots de passe ou imprimez-les.",
    copy: "Copier",
    download: "Télécharger",
    fileHeading:
      "Codes de récupération Assistant Workshop pour {account}. Chaque code ne fonctionne qu’une fois.",
    saved: "J’ai conservé les codes en lieu sûr",
    continue: "Continuer",
  },
  stepUp: {
    title: "Confirmez votre identité",
    description: "Cette action demande une nouvelle confirmation.",
    totp: "Saisissez le code de votre application d’authentification.",
    loginCode: "Nous avons envoyé un code à {destination}. Saisissez-le ici.",
    sending: "Envoi d’un code…",
    code: "Code reçu",
    confirm: "Confirmer",
    confirming: "Vérification…",
    resend: "Envoyer un nouveau code",
    confirmed: "Confirmé. C’est en cours.",
  },
  errors: {
    wrongCode: "Le code est erroné ou a déjà été utilisé. Essayez le code le plus récent.",
    expired: "Cette connexion a expiré. Recommencez.",
    tooManyAttempts: "Trop de codes erronés. Reconnectez-vous.",
    codeFormat: "Saisissez les 6 chiffres",
  },
};
