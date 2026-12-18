/** `closure.*` texts of closing and deleting a business or an account, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { closureEn } from "./closure.en";

export const closureFr: Translation<typeof closureEn> = {
  banner: {
    label: "Fermeture de l’établissement",
    title: "Cet établissement est en cours de fermeture",
    countdown: {
      one: "Tout son contenu sera définitivement supprimé dans {count} jour, le {date}",
      other: "Tout son contenu sera définitivement supprimé dans {count} jours, le {date}",
    },
    due: "Les 30 jours sont écoulés : la suppression commence dans l’heure.",
    deleting: "L’établissement est en cours de suppression. Il n’est plus possible de l’arrêter.",
    unpaid: "Il a été fermé parce que l’abonnement a pris fin sans paiement.",
    keep: "Conserver l’établissement",
    pay: "Payer pour le conserver",
    open: "Détails de la fermeture",
    kept: "L’établissement est de nouveau ouvert",
  },
  zone: {
    title: "Fermer cet établissement",
    description:
      "Lorsque l’établissement cesse d’utiliser l’assistant. Un propriétaire peut changer d’avis pendant 30 jours ; ensuite, l’établissement est définitivement supprimé.",
    willPause: "L’assistant cesse de répondre aux clients, et tous les canaux sont déconnectés.",
    willStopCharges: "Les prélèvements automatiques s’arrêtent : plus rien n’est facturé.",
    willDelete:
      "Après 30 jours, tout le contenu de l’établissement est définitivement supprimé : conversations, clients, réservations, enregistrements, fichiers et connaissances.",
    willKeep: "Les factures émises et le journal d’audit sont conservés aussi longtemps que la loi l’exige.",
    exportFirst: "Téléchargez d’abord une copie complète des données",
    action: "Fermer l’établissement…",
    dialogTitle: "Fermer l’établissement ?",
    dialogDescription:
      "L’assistant cesse de répondre et les canaux sont déconnectés dès maintenant. L’établissement sera définitivement supprimé dans 30 jours, sauf si un propriétaire le conserve.",
    confirm: "Fermer l’établissement",
    closing: "Fermeture…",
    closed: "L’établissement est en cours de fermeture",
    pendingTitle: "L’établissement est en cours de fermeture",
    closedBy: "Fermé par {name} le {date}",
    closedOn: "Fermé le {date}",
    unpaidHint: "Il a été fermé parce que l’abonnement a pris fin sans paiement : payez dans Facturation, puis conservez l’établissement ici.",
    keepHint: "Le conserver rétablit les canaux ; réactivez l’assistant quand vous le souhaitez.",
    keep: "Conserver l’établissement",
    billing: "Ouvrir la facturation",
    export: "Télécharger les données",
    deletingTitle: "L’établissement est en cours de suppression",
    deletingDescription:
      "La suppression a commencé et ne peut plus être arrêtée. Les propriétaires recevront le certificat de suppression dans Compte → Sécurité.",
  },
  account: {
    title: "Supprimer votre compte",
    description:
      "Vous déconnecte partout et supprime vos moyens de connexion (clés d’accès, application d’authentification, codes de récupération), vos paramètres de notification et les notifications de l’application. Vous quittez tous les établissements dont vous faites partie ; leurs propres données leur restent.",
    ownerNote: "Le dernier propriétaire d’un établissement doit d’abord le fermer (Paramètres → Établissement) ou nommer un autre membre propriétaire.",
    platformNote: "Les membres de l’équipe de la plateforme quittent l’équipe (Administration → Équipe) avant de supprimer leur compte.",
    action: "Supprimer le compte…",
    dialogTitle: "Supprimer votre compte ?",
    dialogDescription: "Cette action est irréversible. Vous pourrez vous réinscrire plus tard avec le même e-mail ou le même téléphone, en tant que nouveau compte.",
    confirm: "Supprimer le compte",
    deleting: "Suppression…",
    lastOwner: "{names} n’a pas d’autre propriétaire que vous. Fermez d’abord l’établissement dans ses Paramètres → Établissement, ou nommez un autre membre propriétaire.",
    lastBrandOwner: "L’enseigne {names} n’a pas d’autre propriétaire que vous. Nommez d’abord une autre personne propriétaire de l’enseigne.",
    lastOwnerUnnamed: "Un établissement ou une enseigne n’a pas d’autre propriétaire que vous. Fermez l’établissement d’abord, ou nommez une autre personne propriétaire.",
    platformTeam: "Les membres de l’équipe de la plateforme quittent l’équipe (Administration → Équipe) avant de supprimer leur compte.",
  },
  deletions: {
    title: "Établissements supprimés",
    description: "Les établissements dont vous étiez propriétaire qui ont été fermés et supprimés. Chaque certificat indique ce qui a été supprimé, quand, et ce que la loi impose de conserver.",
    reasonOwner: "Fermé par un propriétaire",
    reasonUnpaid: "Fermé après la fin de l’abonnement impayé",
    inProgress: "En cours de suppression",
    completedOn: "Supprimé le {date}",
    startedOn: "Suppression commencée le {date}",
    certificate: "Certificat (PDF)",
    downloading: "Téléchargement…",
  },
};
