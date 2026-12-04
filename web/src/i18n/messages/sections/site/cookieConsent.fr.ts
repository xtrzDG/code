/** `cookieConsent.*`: il banner dei cookie del sito pubblico, il modo per riaprirlo dal piè di pagina e la pagina dell'informativa (/[locale]/cookies), italiano. */

import type { Translation } from "../../../translate";
import type { cookieConsentEn } from "./cookieConsent.en";

export const cookieConsentFr: Translation<typeof cookieConsentEn> = {
  title: "Cookies sur ce site",
  text: "Nous utilisons les cookies nécessaires au fonctionnement du site. Avec votre consentement, nous retenons aussi la page ou le lien qui vous a amené ici la première fois, pour savoir d’où viennent les établissements qui s’inscrivent. Nous n’utilisons ni cookies publicitaires ni cookies de traçage tiers. Vous pouvez modifier votre choix à tout moment via « Paramètres des cookies » en bas de la page.",
  statementLink: "Lire la politique relative aux cookies",
  accept: "Accepter",
  reject: "Refuser",
  close: "Fermer et continuer sans accepter",
  failed: "Votre choix n’a pas pu être enregistré. Veuillez réessayer.",
  settings: "Paramètres des cookies",
  nav: "Politique relative aux cookies",
  description: "Les cookies qu’utilisent le site et l’espace de la plateforme, le rôle de chacun, leur durée de conservation et la manière de donner ou de retirer votre consentement.",
};
