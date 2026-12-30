/** `adminTeam.*` texts of the platform admin team page, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminTeamEn } from "./adminTeam.en";

export const adminTeamFr: Translation<typeof adminTeamEn> = {
  nav: "Équipe",
  title: "Équipe d’administration",
  description:
    "Qui peut ouvrir les pages d’administration et ce que chaque rôle peut faire. Chaque modification est consignée dans le journal d’audit.",
  roles: {
    super: "Super-administrateur",
    support_readonly: "Support (lecture seule)",
    billing: "Facturation",
  },
  roleHints: {
    super: "Tout : clients, opérations, indicateurs, l’équipe ; modifications dans l’espace d’un client quand le propriétaire l’autorise.",
    support_readonly: "Les clients et la santé de la plateforme ; ouvre l’espace d’un client pendant une heure, en lecture seule.",
    billing: "Les clients, leur compte (essai, remises, crédit, paiements manuels, formule), les notes et les indicateurs de croissance ; n’ouvre jamais l’espace d’un client.",
  },
  you: "Vous",
  notSignedIn: "Ne s’est pas encore connecté",
  addedBy: "Ajouté par {name} {date}",
  addedOn: "Ajouté depuis la page Équipe {date}",
  bootstrapped: "Depuis les listes PLATFORM_ADMIN_* {date}",
  role: "Rôle",
  roleFor: "Rôle de {name}",
  changed: "Rôle modifié",
  remove: "Retirer",
  removeLabel: "Retirer {name} de l’équipe",
  removeTitle: "Retirer {name} de l’équipe d’administration ?",
  removeDescription: "La personne perd l’accès aux pages d’administration dès sa prochaine requête.",
  removed: "Retiré de l’équipe",
  add: "Ajouter une personne",
  addTitle: "Ajouter une personne à l’équipe d’administration",
  addDescription:
    "Elle aura accès aux pages d’administration à sa prochaine connexion avec ce numéro de téléphone ou cet e-mail, et devra configurer une application d’authentification.",
  by: "Se connecte avec",
  byPhone: "Numéro de téléphone",
  byEmail: "Adresse e-mail",
  phone: "Numéro de téléphone",
  email: "Adresse e-mail",
  added: "Ajouté à l’équipe",
  lastSuper: "L’équipe a besoin d’au moins un super-administrateur : attribuez d’abord ce rôle à quelqu’un d’autre.",
};
