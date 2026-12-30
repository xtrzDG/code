/** `loginOptions.*` texts of the sign-in code channels, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { loginOptionsEn } from "./loginOptions.en";

export const loginOptionsFr: Translation<typeof loginOptionsEn> = {
  channelLabel: "Recevoir le code par",
  noEmail: "Les codes de connexion ne peuvent pas être envoyés par e-mail pour le moment.",
  noPhoneChannels: "Les codes de connexion ne peuvent pas être envoyés aux numéros de téléphone de ce pays pour le moment.",
  useEmail: "Se connecter par e-mail",
  usePhone: "Se connecter avec un numéro de téléphone",
  nothingAvailable: "La connexion est temporairement indisponible. Veuillez réessayer plus tard.",
  restricted: "L’inscription n’est pas disponible dans ce pays.",
};
