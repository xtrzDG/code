/** `setupGuide.*` in French: the setup guide card and milestones (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { setupGuideEn } from "./setupGuide.en";

export const setupGuideFr: Translation<typeof setupGuideEn> = {
  titleSetup: "Configurez votre assistant",
  titleLive: "Attirez vos premiers clients",
  descriptionSetup: "Chaque étape reprend là où vous vous étiez arrêté. L’assistant répond aux clients une fois publié.",
  liveSince: "Répond aux clients depuis le {date}",
  minutesLeft: { one: "environ {count} minute restante", other: "environ {count} minutes restantes" },
  continueSetup: "Poursuivre la configuration",
  afterLaunchHint: "Après le lancement : un test depuis votre téléphone, un deuxième canal et le lien pour les clients.",
  minutes: "{count} min",
  optional: "facultatif",
  skip: "Ignorer",
  unskip: "Rétablir",
  skipLabel: "Ignorer « {step} »",
  unskipLabel: "Rétablir « {step} »",
  status: {
    next: "Suivante",
    skipped: "Ignorée",
  },
  phone: {
    description: "Pointez l’appareil photo de votre téléphone vers le code et écrivez à l’assistant comme le ferait un client.",
    qrAlt: "Code QR de {link}",
    copyLink: "Copier le lien",
    unavailable: "La page de chat est désactivée. Activez le chat du site dans Canaux, ou écrivez depuis votre téléphone à une messagerie connectée.",
    orTelegram: "Ou sur Telegram :",
    listening: "En attente de votre message…",
    hint: "L’étape est terminée dès que votre message arrive.",
    success: "Ça marche : votre message est bien parvenu à l’assistant.",
    hide: "Masquer",
  },
  finished: {
    title: "Tout est prêt",
    description: "L’assistant répond aux clients, et ils savent où le trouver.",
    dismiss: "Masquer cette carte",
  },
  wins: {
    title: "Étapes franchies",
    first_conversation: "Première conversation avec un client",
    first_booking: "Première réservation",
    first_after_hours_booking: "Première réservation hors horaires",
  },
  ring: {
    title: "Configuration",
    label: "Configuration {percent} % terminée",
    short: "{percent} %",
  },
  celebrations: {
    first_conversation: {
      title: "Le premier client a écrit",
      description: "L’assistant a répondu. La conversation se trouve dans la boîte de réception.",
    },
    first_booking: {
      title: "La première réservation",
      description: "L’assistant a pris une réservation tout seul.",
    },
    first_after_hours_booking: {
      title: "Une réservation pendant votre fermeture",
      description: "Un client a réservé hors horaires, et personne n’a eu à décrocher.",
    },
    openInbox: "Ouvrir la boîte de réception",
    openBookings: "Ouvrir les réservations",
    close: "Fermer",
  },
};
