/** `adminSecurity.*` texts of the platform admin's Encryption keys page, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminSecurityEn } from "./adminSecurity.en";

export const adminSecurityFr: Translation<typeof adminSecurityEn> = {
  nav: "Clés de chiffrement",
  title: "Clés de chiffrement",
  description: "Les clés qui scellent les jetons des canaux et des calendriers, et le passage de chaque jeton enregistré à la clé la plus récente.",
  ring: {
    title: "Trousseau de clés",
    keyCount: "Clés dans le trousseau",
    single: "Une seule clé scelle et ouvre tout. Pour la changer, placez une nouvelle clé en premier dans ENCRYPTION_KEYS, déployez, puis rechiffrez ici.",
    several: {
      one: "La première clé scelle tout ce qui est nouveau ; {count} clé plus ancienne n’ouvre que ce qu’elle a scellé. Rechiffrez, puis retirez-la comme l’indique le runbook.",
      other: "La première clé scelle tout ce qui est nouveau ; {count} clés plus anciennes n’ouvrent que ce qu’elles ont scellé. Rechiffrez, puis retirez-les comme l’indique le runbook.",
    },
  },
  run: {
    title: "Rechiffrement",
    description: "Chaque jeton de canal et de calendrier est scellé de nouveau avec la clé la plus récente, et les webhooks Telegram sont réenregistrés avec son secret.",
    start: "Rechiffrer les jetons enregistrés",
    confirmTitle: "Rechiffrer tous les jetons enregistrés ?",
    confirmBody:
      "Le traitement en arrière-plan scelle de nouveau chaque jeton de canal et de calendrier avec la clé la plus récente et réenregistre les webhooks Telegram. Les clients ne remarquent rien. L’exécution est inscrite au journal d’audit.",
    confirm: "Rechiffrer",
    starting: "Démarrage…",
    started: "Rechiffrement mis en file d’attente",
    alreadyRunning: "Un rechiffrement est déjà en cours.",
    none: "Aucun rechiffrement pour l’instant",
    noneDescription: "Lancez-en un après avoir placé une nouvelle clé en premier dans ENCRYPTION_KEYS. Avec une seule clé, il vérifie seulement que chaque jeton s’ouvre.",
    status: {
      queued: "En file d’attente",
      running: "En cours",
      done: "Terminé",
      failed: "Échoué",
    },
    facts: {
      requested: "Demandé",
      started: "Démarré",
      finished: "Terminé",
      keys: "Clés dans le trousseau à ce moment",
      total: "Jetons vérifiés",
      current: "Déjà sur la clé la plus récente",
      rotated: "Scellés de nouveau",
      unreadable: "Impossibles à ouvrir",
      webhooksRenewed: "Webhooks Telegram réenregistrés",
      webhooksFailed: "Webhooks Telegram non enregistrés",
    },
    verdict: {
      working: "Le rechiffrement est en cours. Cette page se met à jour d’elle-même.",
      clean: "Chaque jeton enregistré est scellé avec la clé la plus récente. Les anciennes clés peuvent être retirées une fois expirés les liens de notification et les enregistrements d’appels qu’elles ont scellés (voir le runbook).",
      cleanSingle: "Chaque jeton enregistré s’ouvre avec l’unique clé du trousseau.",
      unreadable: {
        one: "{count} jeton ne s’ouvre avec aucune clé : son propriétaire doit reconnecter ce canal.",
        other: "{count} jetons ne s’ouvrent avec aucune clé : leurs propriétaires doivent reconnecter ces canaux.",
      },
      webhooks: {
        one: "{count} webhook Telegram n’a pas pu être réenregistré : rechiffrez de nouveau plus tard.",
        other: "{count} webhooks Telegram n’ont pas pu être réenregistrés : rechiffrez de nouveau plus tard.",
      },
      failed: "L’exécution s’est arrêtée : {error}. Relancez-la ; les jetons déjà déplacés le restent.",
      keysChanged: {
        one: "Le trousseau a changé après cette exécution ({then} clé alors, {now} maintenant) : rechiffrez de nouveau.",
        other: "Le trousseau a changé après cette exécution ({then} clés alors, {now} maintenant) : rechiffrez de nouveau.",
      },
    },
  },
};
