/** `quickReplies.*` texts of Settings → Quick replies, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { quickRepliesEn } from "./quickReplies.en";

export const quickRepliesFr: Translation<typeof quickRepliesEn> = {
  description:
    "Les réponses que votre équipe envoie souvent, disponibles dans chaque langue de votre établissement. Dans une conversation, tapez / pour en insérer une : le nom du client et sa réservation se remplissent d’eux-mêmes.",
  add: "Nouvelle réponse rapide",
  loading: "Chargement des réponses rapides…",
  emptyTitle: "Aucune réponse rapide pour l’instant",
  emptyDescription: "Horaires d’ouverture, itinéraire, « nous vous rappelons » : écrivez-les une fois, envoyez-les en deux touches.",
  listLabel: "Réponses rapides",
  languages: "Langues",
  variablesUsed: "Remplit",
  edit: "Modifier",
  editLabel: "Modifier la réponse rapide « {title} »",
  delete: "Supprimer",
  deleteLabel: "Supprimer la réponse rapide « {title} »",
  confirmDelete: {
    title: "Supprimer cette réponse rapide ?",
    description: "« {title} » disparaît du sélecteur pour toute l’équipe.",
    confirm: "Supprimer",
  },
  deleted: "Réponse rapide supprimée",
  saved: "Réponse rapide enregistrée",
  editor: {
    newTitle: "Nouvelle réponse rapide",
    editTitle: "Modifier la réponse rapide",
    description: "Rédigez-la dans chaque langue de vos clients. Le personnel voit le texte dans la langue de la conversation.",
    title: "Nom",
    titleHint: "Ce que l’équipe voit dans le sélecteur.",
    shortcut: "Raccourci",
    shortcutHint: "À taper après / dans le champ de réponse : lettres, chiffres, - et _.",
    shortcutInvalid: "Utilisez uniquement des lettres, des chiffres, - et _, sans espaces.",
    texts: "Texte",
    textIn: "Texte en {language}",
    textHint: "Laissez une langue vide si vous n’en avez pas besoin. Au moins un texte est requis.",
    needOneText: "Écrivez le texte dans au moins une langue.",
    insert: "Insérer",
    insertLabel: "Insérer {variable} dans le texte en {language}",
    save: "Enregistrer",
    saving: "Enregistrement…",
    cancel: "Annuler",
    length: "{count} / {max}",
  },
  variables: {
    name: "Nom du client",
    booking_time: "Heure de la réservation",
    business_name: "Nom de l’établissement",
  },
  errors: {
    shortcut_taken: "Une autre réponse rapide utilise déjà ce raccourci.",
    too_many_quick_replies: "Un établissement peut garder 100 réponses rapides au maximum. Supprimez-en une que vous n’utilisez plus.",
    unknown_variable: "Seuls {name}, {booking_time} et {business_name} peuvent être remplis. Vérifiez les accolades dans le texte.",
    duplicate_language: "Chaque langue ne peut avoir qu’un texte.",
  },
};
