/** `devices.*` texts of Account → Security, signed-in devices, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { devicesEn } from "./devices.en";

export const devicesFr: Translation<typeof devicesEn> = {
  title: "Appareils connectés",
  description:
    "Chaque navigateur et téléphone connecté à votre compte. Une session que personne n’utilise pendant 7 jours se ferme d’elle-même.",
  descriptionAdmin:
    "Chaque navigateur et téléphone connecté à votre compte. En tant qu’administrateur de la plateforme, une session se ferme après 12 heures sans utilisation et un jour après la connexion.",
  thisDevice: "Cet appareil",
  kind: {
    desktop: "Ordinateur",
    phone: "Téléphone",
    tablet: "Tablette",
    unknown: "Appareil",
  },
  on: "{browser} sur {system}",
  signedIn: "Connecté le {date}",
  lastUsed: "Dernière utilisation : {date}",
  from: "depuis {address}",
  fromCountry: "depuis {address} ({country})",
  twoFactor: "Avec un second facteur",
  oneFactor: "Avec un code de connexion",
  ends: "Se ferme d’elle-même le {date}",
  end: "Déconnecter",
  endLabel: "Déconnecter {device}",
  endTitle: "Déconnecter cet appareil ?",
  endDescription: "Quiconque l’utilise devra se reconnecter.",
  ended: "L’appareil est déconnecté",
  endOthers: "Déconnecter tous les autres",
  endOthersTitle: "Déconnecter tous les autres appareils ?",
  endOthersDescription:
    "Chaque navigateur et téléphone, sauf celui-ci, devra se reconnecter.",
  endedOthers: {
    one: "{count} appareil déconnecté",
    other: "{count} appareils déconnectés",
  },
  endAll: "Déconnecter partout",
  endAllTitle: "Déconnecter tous les appareils, y compris celui-ci ?",
  endAllDescription:
    "Chaque navigateur et téléphone, celui-ci compris, devra se reconnecter. À utiliser si vous pensez que quelqu’un d’autre a accès à votre compte.",
  onlyThis: "Seul cet appareil est connecté.",
  notYou:
    "Vous ne reconnaissez pas un appareil ? Déconnectez-le, puis activez l’application d’authentification ci-dessus.",
};
