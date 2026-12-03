/** `adminAudit.*` texts of /admin/audit, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminAuditEn } from "./adminAudit.en";

export const adminAuditFr: Translation<typeof adminAuditEn> = {
  nav: "Journaux d’audit",
  title: "Journaux d’audit",
  description: "Le contrôle quotidien d’intégrité de chaque journal d’audit, et le journal propre à la plateforme : connexions échouées, blocages, déconnexions et rotations de clés.",
  chains: {
    title: "Contrôle d’intégrité",
    platform: "Journal de la plateforme",
    intact: "Journaux inchangés",
    broken: "Journaux modifiés",
    allIntact: "Les derniers contrôles ont trouvé le journal de chaque établissement tel qu’il a été écrit.",
    brokenList: "Journaux trouvés modifiés",
    business: "Établissement",
    entry: "Entrée",
    problem: "Problème",
    checked: "Contrôlé",
    platformName: "Plateforme",
  },
  log: {
    title: "Journal de la plateforme",
    description: "Les entrées qui ne concernent aucun établissement, les plus récentes en premier. L’adresse d’un code de connexion n’apparaît que sous forme d’empreinte à clé, jamais en clair.",
    filters: "Filtrer le journal de la plateforme",
    event: "Événement",
    allEvents: "Tous les événements",
    when: "Quand",
    what: "Quoi",
    who: "Qui",
    address: "Adresse réseau",
    entry: "Entrée",
    empty: "Aucune entrée pour l’instant",
    emptyFiltered: "Aucune entrée pour cet événement",
    unknownPerson: "Personne inconnue",
    system: "Système",
    restricted: "Le journal de la plateforme affiche les connexions de chacun avec leurs adresses réseau : seuls les administrateurs autorisés à lire le journal de sécurité peuvent le voir.",
  },
  events: {
    login_failed: "Code erroné",
    otp_locked: "Code bloqué",
    mfa_locked: "Seconde étape bloquée",
    logout: "Déconnexion",
    key_rotation: "Rotation de clé",
  },
};
