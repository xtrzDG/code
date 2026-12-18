/** `securityNudge.*` texts of the owner's second-factor banner, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { securityNudgeEn } from "./securityNudge.en";

export const securityNudgeFr: Translation<typeof securityNudgeEn> = {
  title: "Protégez les données de vos clients : activez un second facteur",
  description:
    "Avec une clé d’accès ou une application d’authentification, un code de connexion volé ne suffit pas à ouvrir votre espace.",
  teamGrew:
    "Votre équipe s’est agrandie : davantage de personnes peuvent accéder aux données de vos clients. Activez un second facteur.",
  action: "Activer",
  dismiss: "Plus tard",
};
