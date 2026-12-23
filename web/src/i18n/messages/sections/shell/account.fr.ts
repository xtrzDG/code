/** `account.*` texts of the user menu, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { accountEn } from "./account.en";

export const accountFr: Translation<typeof accountEn> = {
  menu: "Compte et préférences",
  signedInAs: "Connecté en tant que",
  preferences: "Préférences",
  businesses: "Tous les établissements",
  admin: "Administration de la plateforme",
  install: "Installer l’application",
  installHint: "Ouvrez votre espace depuis l’écran d’accueil ou le Dock, comme une application.",
  installIosTitle: "Installer l’application sur iPhone ou iPad",
  installIosSteps: "Dans Safari, touchez Partager en bas de l’écran, puis « Sur l’écran d’accueil ».",
  motion: "Réduire les animations",
  motionHint: "Garde votre espace immobile sur cet appareil : ni animations, ni chiffres qui défilent, ni effets 3D. Le réglage de votre appareil est toujours respecté.",
};
