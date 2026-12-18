/** `platformStatus.*` texts of the public status page and the announcement banner, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { platformStatusEn } from "./platformStatus.en";

export const platformStatusFr: Translation<typeof platformStatusEn> = {
  title: "État de la plateforme",
  description: "Si les chats avec les clients, les canaux, les appels et votre espace fonctionnent en ce moment, et comment se sont passés les 90 derniers jours.",
  overall: {
    operational: "Tout fonctionne",
    maintenance: "Une maintenance prévue est en cours",
    degraded: "Certaines parties sont plus lentes que d’habitude",
    outage: "Certaines parties ne fonctionnent pas en ce moment",
    no_data: "Rien n’a encore été mesuré",
  },
  levels: {
    operational: "Fonctionne",
    maintenance: "En maintenance",
    degraded: "Lent",
    outage: "Hors service",
    no_data: "Pas de données",
  },
  components: {
    chat: "Chat du site et page de chat",
    meta: "WhatsApp, Instagram et Messenger",
    telegram: "Telegram",
    voice: "Appels téléphoniques",
    cabinet: "Espace et connexion",
    payments: "Paiements et acomptes",
  },
  checkedAt: "Vérifié {time}",
  monitoringDelayed: {
    title: "Les vérifications internes de la plateforme ont du retard",
    minutesAgo: {
      one: "La dernière vérification date d’il y a {count} minute.",
      other: "La dernière vérification date d’il y a {count} minutes.",
    },
    at: "Dernière vérification : {time}",
    body: "Tant que les vérifications n’ont pas rattrapé leur retard, personne ne peut garantir les niveaux ci-dessous : les chats sont donc affichés comme plus lents.",
  },
  componentsTitle: "Parties de la plateforme",
  historyLabel: "{component} : les 90 derniers jours",
  historyStart: "Il y a 90 jours",
  historyEnd: "Aujourd’hui",
  uptime: {
    one: "{share} sans incident sur {count} jour",
    other: "{share} sans incident sur {count} jours",
  },
  observingSince: "Observé depuis le {date}",
  noHistory: "Aucun jour mesuré pour l’instant",
  day: "{day} : {level}",
  announcementLevels: {
    info: "Information",
    maintenance: "Maintenance prévue",
    degraded: "Ralentissement",
    outage: "Panne",
  },
  activeTitle: "En ce moment",
  scheduled: "Prévu",
  starts: "Début : {time}",
  since: "Depuis : {time}",
  expectedEnd: "Fin prévue : {time}",
  resolved: "Résolu : {time}",
  updated: "Mis à jour : {time}",
  affects: "Concerne : {components}",
  pastTitle: "Incidents passés",
  pastEmpty: "Aucun incident au cours des 90 derniers jours.",
  unreachable: {
    title: "L’état ne peut pas être chargé",
    body: "Cette page ne parvient pas à joindre la plateforme pour le moment. Si les chats ne fonctionnent pas non plus, écrivez au support : l’équipe est déjà au courant.",
  },
  selfMeasured: "La plateforme se vérifie elle-même toutes les cinq minutes ; l’équipe ajoute ce qu’elle sait.",
  openCabinet: "Ouvrir votre espace",
  banner: {
    region: "Annonce de la plateforme",
    details: "Détails",
    dismiss: "Masquer",
  },
};
