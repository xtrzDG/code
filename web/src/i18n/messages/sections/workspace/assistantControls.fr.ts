/** `assistantControls.*` texts of Settings → General's assistant controls card, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantControlsEn } from "./assistantControls.en";

export const assistantControlsFr: Translation<typeof assistantControlsEn> = {
  title: "Contrôles de l’assistant",
  description: "Arrêtez immédiatement l’assistant s’il se comporte mal : le changement s’applique dès le message suivant.",
  handOver: {
    label: "Transmettre tous les clients à l’équipe",
    hint: "Les nouveaux messages attendent votre équipe dans la boîte de réception, et les appels vont à votre numéro de renvoi.",
  },
  actions: {
    title: "Ce que l’assistant peut faire",
    hint: "Une action désactivée est refusée ; l’assistant enregistre une demande ou transmet le client à un collègue à la place.",
    allOn: "Toutes activées",
    someOff: "Certaines désactivées",
    create_booking: "Créer des réservations",
    reschedule_booking: "Déplacer des réservations",
    cancel_booking: "Annuler des réservations",
    join_waitlist: "Inscrire des clients sur la liste d’attente",
    create_lead: "Prendre des demandes et des commandes",
    send_link: "Envoyer des liens",
    send_payment_link: "Envoyer des liens de paiement d’acompte",
  },
  ownerOnly: "Seuls les propriétaires peuvent modifier ce paramètre.",
  handedOver: "Tous les clients vont désormais à votre équipe",
  resumed: "L’assistant répond de nouveau tout seul",
  actionOff: "Action désactivée",
  actionOn: "Action activée",
};
