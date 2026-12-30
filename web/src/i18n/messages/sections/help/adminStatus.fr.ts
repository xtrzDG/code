/** `adminStatus.*` texts of the admin's status announcements, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminStatusEn } from "./adminStatus.en";

export const adminStatusFr: Translation<typeof adminStatusEn> = {
  title: "Annonces de la page d’état",
  description: "Ce qu’affichent la page d’état publique et le bandeau en haut de chaque espace. Chaque modification figure dans le journal d’audit.",
  create: "Nouvelle annonce",
  openPage: "Ouvrir la page d’état",
  none: "Aucune annonce pour l’instant",
  noneDescription: "Rédigez-en une quand une partie de la plateforme est en panne, lente ou sur le point d’être en maintenance.",
  status: {
    active: "En cours",
    resolved: "Résolue",
  },
  edit: "Mettre à jour",
  resolve: "Résoudre",
  resolveTitle: "Marquer cette annonce comme résolue ?",
  resolveBody: "Le bandeau disparaît de tous les espaces, et la page d’état la range parmi les incidents passés.",
  published: "Annonce publiée",
  saved: "Annonce mise à jour",
  resolvedToast: "Annonce résolue",
  form: {
    createTitle: "Nouvelle annonce",
    editTitle: "Mettre à jour l’annonce",
    description: "Les propriétaires la voient immédiatement sur la page d’état et en haut de leur espace.",
    level: "Niveau",
    levelHints: {
      info: "Une information : aucune partie de la plateforme n’est marquée comme touchée.",
      maintenance: "Travaux prévus : indiquez une heure de début pour les annoncer à l’avance.",
      degraded: "Fonctionne, mais plus lentement ou avec quelques échecs.",
      outage: "Ne fonctionne pas. Les propriétaires ne peuvent pas masquer ce bandeau.",
    },
    components: "Parties touchées",
    componentsHint: "Tant que l’annonce est active, chaque partie choisie affiche ce niveau sur la page d’état.",
    textLabel: "Texte en {language}",
    textHint: "L’anglais est obligatoire. Les propriétaires dont la langue est laissée vide lisent le texte anglais.",
    startsAt: "Début",
    startsAtHint: "Vide : maintenant. Une heure ultérieure annonce des travaux prévus.",
    expectedEnd: "Fin prévue",
    timeZone: "Les heures sont dans le fuseau horaire de cet appareil.",
    publish: "Publier",
    save: "Enregistrer",
    saving: "Enregistrement…",
    errors: {
      textRequired: "Rédigez le texte anglais : au moins 3 caractères.",
      textShort: "Au moins 3 caractères, ou laissez vide.",
      componentsRequired: "Choisissez au moins une partie touchée.",
      time: "Saisissez une date et une heure.",
      endBeforeStart: "La fin doit être postérieure au début et dans le futur.",
      startTooLate: "Le début peut être fixé au plus tard dans 60 jours.",
    },
  },
};
