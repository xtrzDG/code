/** `adminSessions.*` texts of the admin's client page, team sign-ins, in French. */

import type { Translation } from "../../../translate";
import type { adminSessionsEn } from "./adminSessions.en";

export const adminSessionsFr: Translation<typeof adminSessionsEn> = {
  title: "Connexions de l’équipe",
  description:
    "Qui, dans l’équipe de ce client, est connecté, et sur combien d’appareils. En cas de téléphone perdu ou de compte peut-être piraté, fermez toutes les sessions de cette personne : elle devra se reconnecter.",
  roles: {
    owner: "Propriétaire",
    staff: "Personnel",
    agency: "Agence",
  },
  unnamed: "Membre sans nom",
  devices: {
    one: "Connecté sur {count} appareil",
    other: "Connecté sur {count} appareils",
  },
  notSignedIn: "Non connecté",
  /** The card folded into a row on a phone. */
  signedIn: {
    one: "{count} connecté",
    other: "{count} connectés",
  },
  lastUsed: "Dernière utilisation : {date}",
  end: "Fermer les sessions",
  endLabel: "Fermer les sessions de {name}",
  endTitle: "Fermer toutes les sessions de {name} ?",
  endDescription:
    "Chaque navigateur et téléphone de {name} devra se reconnecter. Le journal d’audit de la plateforme enregistre que c’est vous qui l’avez fait.",
  ended: {
    one: "{count} session fermée",
    other: "{count} sessions fermées",
  },
};
