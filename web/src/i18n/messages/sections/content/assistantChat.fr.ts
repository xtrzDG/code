/** `assistantChat.*` in French: the test chat (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantChatEn } from "./assistantChat.en";

export const assistantChatFr: Translation<typeof assistantChatEn> = {
  chat: {
    newConversation: "Nouvelle conversation",
    logLabel: "Conversation de test",
    emptyTitle: "Lancez une conversation de test",
    emptyDescription: "Demandez ce que demandent vos clients, dans n’importe quelle langue. Ou essayez l’une de ces questions :",
    suggestions: {
      hours: "Quels sont vos horaires d’ouverture ?",
      price: "Combien ça coûte ?",
      booking: "Je voudrais réserver pour demain à 19 h pour 4 personnes",
      human: "Puis-je parler à quelqu’un ?",
    },
    typing: "L’assistant écrit…",
    choicesLabel: "Choix de réponse",
    inputLabel: "Votre message",
    placeholder: "Écrivez un message…",
    inputHint: {
      one: "Entrée pour envoyer, Maj+Entrée pour aller à la ligne. {count} caractère au maximum.",
      other: "Entrée pour envoyer, Maj+Entrée pour aller à la ligne. {count} caractères au maximum.",
    },
    send: "Envoyer",
    failed: "Non envoyé.",
    silent: "L’assistant ne répond plus : la conversation a été transmise à une personne.",
    handedOffTitle: "Transmise à une personne",
    handedOffDescription: "Dans un vrai chat, votre personnel répondrait maintenant : l’assistant ne répond donc plus. Lancez une nouvelle conversation pour continuer à tester.",
    guardRewritten: "Chiffres vérifiés et corrigés",
    guardHandedOff: "Transmise : doute sur un chiffre",
    handedOff: "Transmise à une personne",
    bookingsCreated: { one: "Réservation de test créée", other: "{count} réservations de test créées" },
    leadsCreated: { one: "Demande de test créée", other: "{count} demandes de test créées" },
    toolCalls: { one: "{count} appel d’outil", other: "{count} appels d’outils" },
    toolError: "Erreur",
    toolInput: "Entrée",
    toolResult: "Résultat",
    noVersionsTitle: "Rien à tester pour l’instant",
    noVersionsDescription: "Appliquez vos modifications pour préparer la première mise à jour de l’assistant, puis parlez-lui ici.",
    errors: {
      service: "Le modèle de langage n’est pas disponible pour le moment. Réessayez dans une minute.",
    },
  },
};
