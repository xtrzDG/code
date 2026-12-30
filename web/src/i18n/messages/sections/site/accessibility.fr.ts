/** `accessibility.*`: la dichiarazione di accessibilità (/[locale]/accessibility), italiano. */

import type { Translation } from "../../../translate";
import type { accessibilityEn } from "./accessibility.en";

export const accessibilityFr: Translation<typeof accessibilityEn> = {
  nav: "Accessibilité",
  description:
    "Le niveau d’accessibilité du site de la plateforme, des pages de chat et de réservation des établissements et de l’espace des propriétaires, ce qui n’est pas encore accessible, et comment signaler un obstacle.",
  title: "Déclaration d’accessibilité",
  lead: "{operator} souhaite que chacun, y compris les personnes en situation de handicap, puisse utiliser son service. Cette déclaration couvre ce site, les pages de chat et le chat de site des établissements, les pages de réservation des clients et l’espace des propriétaires.",
  operatorFallback: "Le fournisseur de ce service",
  basis:
    "Elle suit le modèle publié par l’AgID (l’Agence pour l’Italie numérique) et les exigences d’accessibilité de l’Acte européen sur l’accessibilité (directive (UE) 2019/882) et de la loi italienne 4/2004.",
  statusTitle: "État de conformité",
  statusText:
    "Le service est partiellement conforme aux Règles pour l’accessibilité des contenus web (WCAG) 2.2 au niveau AA, le niveau auquel renvoie la norme européenne EN 301 549. Partiellement conforme signifie que certaines parties ne satisfont pas encore pleinement à ces exigences ; celles que nous connaissons sont listées ci-dessous.",
  limitationsTitle: "Contenus non encore accessibles",
  limitations: {
    legalLanguage:
      "Les textes juridiques (conditions d’utilisation, politique de confidentialité, déclaration relative aux cookies et accord de traitement des données) sont publiés uniquement en anglais ; les versions italiennes sont en préparation. D’ici là, contactez-nous via les coordonnées ci-dessous et nous vous expliquons toute clause en italien, par écrit ou par téléphone.",
    userContent:
      "Les photos et fichiers que les établissements ou leurs clients envoient dans une conversation, ainsi que les textes que les établissements rédigent eux-mêmes, peuvent manquer de description textuelle ou de structure claire : nous ne pouvons pas vérifier tout ce qu’ils publient. Demandez les mêmes informations à l’établissement par téléphone ou par message, ou demandez-nous de transmettre votre demande.",
    thirdParty:
      "Les pages d’autres services vers lesquelles mène la plateforme ne sont pas couvertes par cette déclaration : la vérification anti-robot à la connexion (Cloudflare Turnstile), les pages de paiement (Flitt, Stripe) et les sites web des établissements. Si la vérification anti-robot vous bloque, écrivez-nous et nous vous aidons à vous connecter ; au lieu d’un paiement en ligne, vous pouvez demander à l’établissement un autre moyen de paiement.",
    audit:
      "Aucun audit manuel complet avec des technologies d’assistance (comme les lecteurs d’écran) n’a encore été réalisé : des obstacles que les contrôles automatiques ne détectent pas peuvent donc subsister. Signalez-nous tout obstacle rencontré : nous répondons sous 30 jours et vous indiquons comment obtenir entre-temps ce dont vous aviez besoin.",
  },
  methodTitle: "Comment cette déclaration a été établie",
  methodText:
    "Elle repose sur une auto-évaluation du fournisseur, et non sur un audit réalisé par un expert indépendant. L’outil axe-core contrôle automatiquement les pages publiques, la page de chat, le chat de site, la page de réservation et les pages de l’espace selon ses règles WCAG 2.0, 2.1 et 2.2 aux niveaux A et AA (les pages publiques et celles de l’espace, en thème clair comme en thème sombre). Les outils automatiques ne détectent qu’une partie des problèmes possibles.",
  dateText: "Cette déclaration a été établie le {date} ; elle est revue au moins une fois par an et à chaque évolution importante du service.",
  feedbackTitle: "Retours et contact",
  feedbackText:
    "Si vous rencontrez un obstacle, ou avez besoin d’un élément du service dans un autre format, indiquez-nous la page concernée et ce qui n’a pas fonctionné. Nous répondons sous 30 jours.",
  feedbackEmail: "Écrivez à {email}.",
  feedbackContact: "Utilisez les coordonnées de la page Nous contacter.",
  contactLink: "Nous contacter",
  enforcementTitle: "Voies de recours",
  enforcementText:
    "Si notre réponse ne vous satisfait pas, ou si vous n’en avez reçu aucune sous 30 jours, vous pouvez le signaler à l’AgID (l’Agence pour l’Italie numérique), l’autorité qui veille à l’accessibilité numérique en Italie, au moyen de son formulaire en ligne.",
  enforcementLink: "Signaler à l’AgID (form.agid.gov.it)",
  technologiesTitle: "Technologies utilisées",
  technologiesText:
    "Le service repose sur HTML, CSS, JavaScript et WAI-ARIA, et est conçu pour les versions actuelles de Chrome, Edge, Firefox et Safari sur ordinateur et téléphone.",
};
