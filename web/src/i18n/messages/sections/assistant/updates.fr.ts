/** `updates.*` in French: owner checks in an update, drafts and the test chat target (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { updatesEn } from "./updates.en";

export const updatesFr: Translation<typeof updatesEn> = {
  expectation: {
    must_mention: "la réponse doit mentionner « {text} »",
    must_not_mention: "la réponse ne doit pas mentionner « {text} »",
    must_hand_off: "la réponse doit transmettre le client à une personne",
    must_create_lead: "la réponse doit enregistrer une demande",
  },
  failed: {
    one: "Votre vérification a échoué : « {question} » — {expectation}",
    many: {
      one: "{count} de vos vérifications a échoué",
      other: "{count} de vos vérifications ont échoué",
    },
    rest: "Tout le reste a réussi. Les clients gardent les réponses précédentes jusqu’à ce que la vérification réussisse.",
    result: "Votre vérification a échoué",
    openCheck: "Ouvrir la vérification",
    fixAnswer: "Corriger la réponse",
    answered: "L’assistant a répondu",
    applyAfterFix: "Appliquer les modifications",
  },
  pending: {
    checksTitle: "Vos vérifications",
    checksHint: "La mise à jour pose d’abord ces questions. Si l’une échoue, les clients gardent les réponses précédentes.",
    added: "Nouvelle vérification : « {question} »",
    changed: "Vérification modifiée : « {question} »",
    draftsTitle: "Brouillons",
    draftsHint: "Créés à la main et jamais donnés aux clients. En supprimer un conserve vos modifications.",
    draft: "Brouillon du {date}",
    open: "Ouvrir",
    discard: "Supprimer",
    discardLabel: "Supprimer le brouillon du {date}",
    discardTitle: "Supprimer ce brouillon ?",
    discardDescription: "Les clients ne l’ont jamais reçu. Vos modifications restent : le prochain « Appliquer les modifications » partira d’elles.",
    discarded: "Brouillon supprimé",
    onlyDrafts: "Tout ce que vous avez modifié parvient aux clients. Il reste un brouillon :",
  },
  checkNow: {
    savedTitle: "Vérification enregistrée",
    action: "Vérifier maintenant",
    actionLabel: "Vérifier maintenant : « {question} »",
    checking: "Vérification…",
    hint: "Une conversation de test avec ce que reçoivent les clients actuellement.",
    passed: "Réussie avec ce que reçoivent les clients actuellement.",
    failed: "Échouée avec ce que reçoivent les clients actuellement.",
    errored: "La vérification n’a pas pu se terminer. Réessayez dans une minute.",
    notLive: "Rien ne parvient encore aux clients : la vérification sera lancée au premier « Appliquer les modifications ».",
    limited: "Vous avez lancé beaucoup de vérifications cette heure-ci. Réessayez plus tard.",
    checkedAt: "Vérifiée le {date}",
  },
  language: {
    auto: "La langue de la question",
  },
  chat: {
    target: "Parler avec",
    live: "Ce que reçoivent les clients actuellement",
    changes: "Avec vos modifications",
    history: "Depuis l’historique : mise à jour {number}",
    noteLive: "Vous parlez avec ce que reçoivent les clients actuellement. Les conversations de test ne parviennent ni aux clients, ni au personnel, ni à la facturation.",
    noteChanges: "Vous parlez avec l’assistant incluant vos dernières modifications, avant que les clients ne les reçoivent. Les conversations de test ne parviennent ni aux clients, ni au personnel, ni à la facturation.",
    noteHistory: "Vous parlez avec une mise à jour de l’historique. Les conversations de test ne parviennent ni aux clients, ni au personnel, ni à la facturation.",
  },
  publishGate: {
    adminOnly: "Réservé aux administrateurs de la plateforme",
  },
};
