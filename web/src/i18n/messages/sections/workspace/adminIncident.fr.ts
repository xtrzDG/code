/** `adminIncident.*` texts of "Record incident" on the platform admin's System page, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminIncidentEn } from "./adminIncident.en";

export const adminIncidentFr: Translation<typeof adminIncidentEn> = {
  title: "Enregistrer un incident",
  description:
    "Chaque établissement concerné reçoit une entrée dans son journal d’audit. Une violation de données personnelles envoie aussi la notification de la section 12.1 du DPA à chaque propriétaire de ces établissements.",
  kind: "Type d’incident",
  severity: "Gravité",
  severityHint: "SEV1 : la plupart des clients ne reçoivent aucune réponse, ou des données ont quitté la plateforme. SEV2 : un canal ou une fonction est en panne pour beaucoup. SEV3 : quelques établissements, ou une solution de contournement existe.",
  severityBreach: "Une violation de données personnelles est toujours SEV1.",
  name: "Titre",
  nameHint: "Une ligne pour le journal, sans nom de client.",
  startedAt: "Début",
  detectedAt: "Détection",
  detectedHint: "Le moment où la plateforme en a eu connaissance ; vide pour maintenant. Pour une violation, le délai de notification de 48 heures court à partir d’ici.",
  timeZone: "Les heures sont dans le fuseau horaire de votre appareil.",
  businesses: "Établissements concernés",
  businessesHint: "Identifiants d’établissement (business_…) ou liens vers leurs pages dans Clients, un par ligne.",
  scope: {
    legend: "Quels établissements",
    listed: "Les établissements listés ci-dessous",
    all: "Tous les établissements de la plateforme",
    allHint:
      "Enregistré immédiatement ; le traitement en arrière-plan parcourt ensuite tous les établissements par lots : chacun reçoit son entrée d’audit et, en cas de violation, ses propriétaires reçoivent la notification. Le journal indique l’avancement.",
  },
  announcement: {
    offer: "Publier aussi une annonce d’état",
    offerHint: "Affichée dès maintenant sur la page d’état publique et dans le bandeau de chaque espace ; résolvez-la sur cette page une fois l’incident terminé.",
    title: "Annonce d’état",
  },
  breach: {
    title: "Notification aux propriétaires",
    description:
      "Les propriétaires la reçoivent par e-mail, ou par SMS s’ils n’ont pas d’adresse, dans la langue de leur espace. L’anglais est obligatoire ; ajoutez l’italien pour que chaque propriétaire la lise dans sa langue.",
    subjects: "Personnes concernées (env.)",
    records: "Enregistrements concernés (env.)",
    language: "Langue de la notification",
    complete: "complète",
    partial: "incomplète",
    fields: {
      nature: "Ce qui s’est passé",
      subject_categories: "Catégories de personnes",
      record_categories: "Catégories d’enregistrements",
      likely_consequences: "Conséquences probables",
      measures: "Mesures prises ou envisagées",
    },
  },
  submit: "Enregistrer l’incident",
  submitBreach: "Enregistrer et notifier les propriétaires",
  saving: "Enregistrement…",
  errors: {
    required: "Remplissez ce champ.",
    title: "Écrivez de 3 à 160 caractères.",
    future: "Cette heure est dans le futur.",
    order: "La détection ne peut pas précéder le début.",
    businessIds: "Identifiant d’établissement invalide : {tokens}",
    tooManyBusinesses: "1 000 établissements au maximum.",
    count: "Un nombre entier de 0 à 1 000 000 000.",
    noticeRequired: "La notification en anglais est obligatoire.",
    noticeIncomplete: "Remplissez les cinq textes de cette langue, ou aucun.",
  },
};
