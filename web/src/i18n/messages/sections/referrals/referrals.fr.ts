/** `referrals.*` in French: inviting a business (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { referralsEn } from "./referrals.en";

export const referralsFr: Translation<typeof referralsEn> = {
  title: "Parrainez un établissement : un mois offert",
  lead: "Partagez votre lien avec un établissement que vous connaissez. Quand il paie sa première facture, vous recevez chacun un mois gratuit de votre formule.",
  terms: "Le mois est accordé sous forme d’avoir sur vos prochaines factures. Vos propres autres établissements ne comptent pas.",
  menu: "Parrainer un établissement",
  menuHint: "Un mois offert à chacun",
  linkLabel: "Votre lien de parrainage",
  copy: "Copier le lien",
  share: "Partager",
  shareText: "Nous répondons à nos clients avec {app}. Inscrivez-vous avec mon lien et nous recevons chacun un mois gratuit :",
  showQr: "Afficher le code QR",
  hideQr: "Masquer le code QR",
  qrLabel: "Code QR de votre lien de parrainage",
  noLink: "Votre lien de parrainage n’est pas encore prêt. Réessayez plus tard.",
  loading: "Chargement de votre parrainage…",
  statsLabel: "Vos parrainages",
  invited: "Inscrits",
  paid: "Ont payé",
  rewarded: "Mois gagnés",
  close: "Fermer",
  poweredBy: {
    title: "Lien « Propulsé par »",
    description: "Un petit lien avec votre code de parrainage sous le chat, sur la page du chat et sur la carte imprimée.",
    toggle: "Afficher le lien « Propulsé par »",
    unavailable: "Ce réglage est indisponible pour cet établissement.",
    hidden: "Désactivé : le chat, la page et la carte n’affichent aucun lien.",
    saved: "Enregistré",
    footer: "Propulsé par {app}",
  },
  partnerPortal: "Espace partenaire",
};
