/** `publicDemo.*` texts of the landing page's live demo chat, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { publicDemoEn } from "./publicDemo.en";

export const publicDemoFr: Translation<typeof publicDemoEn> = {
  label: "Démo en direct de l’assistant",
  badge: "Démo en direct",
  sampleBadge: "Exemple",
  footer: "Démo : aucune réservation n’est réelle · merci de ne pas partager de données personnelles",
  pick: "Type d’établissement",
  place: "{niche} · {city}",
  greeting: "Bonjour ! Je suis l’assistant IA de {business}. Demandez-moi ce que vos clients demanderaient : prix, horaires d’ouverture, une réservation.",
  starters: "Essayez de demander",
  genericStarters: {
    hours: "Quels sont vos horaires d’ouverture ?",
    prices: "Combien ça coûte ?",
    place: "Où vous trouvez-vous ?",
  },
  inputLabel: "Votre message à l’assistant de démonstration",
  placeholder: "Écrivez comme le ferait un client…",
  send: "Envoyer",
  typing: "L’assistant écrit…",
  restart: "Recommencer",
  you: "Vous",
  assistant: "Assistant IA",
  outcomes: {
    booking: "Ici, une réservation serait créée",
    request: "Ici, la demande partirait chez votre responsable",
    handoff: "Ici, la conversation serait transmise à une personne",
  },
  messagesLeft: {
    one: "Il vous reste {count} message pour cette heure",
    other: "Il vous reste {count} messages pour cette heure",
  },
  failures: {
    limit: "La démo a reçu beaucoup de messages. Réessayez un peu plus tard, ou créez votre propre assistant : cela prend environ dix minutes.",
    unavailable: "Cette démo est en pause pour le moment. Essayez un autre type d’établissement.",
    offline: "Pas de connexion. Vérifiez votre connexion Internet et réessayez.",
    failed: "Le message n’est pas passé. Réessayez.",
  },
  cta: "Créer le mien",
};
