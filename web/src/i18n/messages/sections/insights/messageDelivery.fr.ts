/** `messageDelivery.*` in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { messageDeliveryEn } from "./messageDelivery.en";

export const messageDeliveryFr: Translation<typeof messageDeliveryEn> = {
  label: "Livraison",
  states: {
    sending: "Envoi…",
    retrying: "Pas encore remis, nouvelle tentative",
    delivered: "Remis",
    failed: "Non remis",
  },
  nextAttempt: "prochaine tentative à {time}",
  reasons: {
    rate_limited: "la messagerie a demandé d’attendre",
    provider_unavailable: "la messagerie n’a pas répondu",
    recipient_refused: "la messagerie l’a refusé (le client a peut-être bloqué l’établissement, ou la fenêtre de 24 heures s’est fermée)",
    template_rejected: "WhatsApp n’a pas accepté le modèle de message",
    channel_disconnected: "le canal n’est plus connecté",
    credential_rejected: "l’accès au canal ne fonctionne plus : reconnectez-le dans Canaux",
    not_configured: "aucun canal ne peut acheminer ce message",
    expired: "il n’était plus d’actualité au moment de partir",
  },
};
