/** `inboxCard.*` in French: the conversation card in the inbox (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { inboxCardEn } from "./inboxCard.en";

export const inboxCardFr: Translation<typeof inboxCardEn> = {
  back: "Retour à la boîte de réception",
  openDetails: "Détails",
  openDetailsOf: "Détails de la conversation avec {name}",
  openNotes: "Notes internes",
  openNotesCount: {
    one: "Notes internes ({count})",
    other: "Notes internes ({count})",
  },
  panelLabel: "À propos de cette conversation",
  panelTabs: "Panneau",
  messageContext: {
    story_reply: "Réponse à votre story",
    story_mention: "Mention dans la story du client",
  },
  offeredChoices: "Options proposées",
  actions: {
    label: "Actions rapides",
    resolve: "Résoudre",
    resolveHint: "L’assistant répond de nouveau à ce client",
    call: "Appeler",
    callLabel: "Appeler le {phone}",
    book: "Réserver",
  },
  work: {
    needsPerson: "Une personne doit répondre",
    request: "Demande",
    requestStatus: "Statut de la demande",
    since: "depuis {time}",
  },
  details: {
    customer: "Client",
    channel: "Canal",
    language: "Langue",
    started: "Commencée",
    lastMessage: "Dernier message",
  },
  technical: {
    title: "Détails techniques",
    hint: "Ce qu’il y a derrière les réponses : la mise à jour de l’assistant qui les a données, ses appels exacts aux données de l’établissement, les jetons et le coût de l’IA.",
    tokens: "Jetons",
    cost: "Coût de l’IA",
    version: "Mise à jour de l’assistant",
    message: "Détails techniques de ce message",
  },
  notes: {
    title: "Notes internes",
    hint: "Seule votre équipe les voit",
    description: "Les notes restent au sein de votre équipe : le client et l’assistant ne les voient jamais.",
    placeholder: "Ce qui a été promis, qui rappelle, ce qu’il faut retenir…",
    add: "Ajouter une note",
    adding: "Enregistrement…",
    added: "Note enregistrée. Seule votre équipe la voit.",
    unknownAuthor: "Ancien membre de l’équipe",
    delete: "Supprimer la note",
    confirmDelete: {
      title: "Supprimer cette note ?",
      description: "Elle disparaîtra pour toute l’équipe.",
      confirm: "Supprimer",
    },
    deleted: "Note supprimée",
    empty: "Aucune note pour l’instant. Une note aide la personne suivante : ce qui a été promis, qui rappelle.",
    loading: "Chargement des notes…",
    length: "{count} / {max}",
  },
  quickReplies: {
    open: "Réponses rapides",
    hint: "Tapez / pour les réponses rapides",
    listLabel: "Réponses rapides",
    loading: "Chargement des réponses rapides…",
    empty: "Aucune réponse rapide pour l’instant.",
    emptyOwner: "Créez les réponses que vous envoyez souvent dans Paramètres → Réponses rapides.",
    manage: "Gérer les réponses rapides",
    noMatch: "Aucune réponse rapide ne correspond à « /{query} ».",
    missing: "À remplir avant l’envoi :",
    fillFieldLabel: "Valeur pour {variable}",
    fill: "Remplir",
    placeholdersLeft: "Remplissez les parties entre accolades avant l’envoi : {variables}.",
    variables: {
      name: "nom du client",
      booking_time: "heure de la réservation",
      business_name: "nom de l’établissement",
    },
  },
  composer: {
    placeholder: "Écrire au client…",
    sendLabel: "Envoyer",
  },
  request: {
    updated: "Demande : {status}",
  },
  resolveConfirm: {
    title: "Marquer comme résolue ?",
    description: "{name} : l’assistant recommence à répondre à ce client.",
    confirm: "Résoudre",
  },
  resolved: "Marquée comme résolue. L’assistant répond de nouveau à ce client.",
  reopened: "La conversation attend de nouveau une personne. L’assistant reste silencieux jusqu’à sa résolution.",
};
