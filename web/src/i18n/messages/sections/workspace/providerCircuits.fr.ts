/** `providerCircuits.*` texts of the admin System page's provider circuits card, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { providerCircuitsEn } from "./providerCircuits.en";

export const providerCircuitsFr: Translation<typeof providerCircuitsEn> = {
  title: "Disjoncteurs des fournisseurs",
  description:
    "Chaque fournisseur par lequel les workers envoient a un disjoncteur. Cinq échecs en une minute l’ouvrent : les messages attendent sans appel, et un essai passe 30 s plus tard. Chaque fournisseur occupe au plus la moitié des fils d’envoi d’un worker.",
  none: "Aucun worker n’a signalé ses disjoncteurs",
  noneDescription: "Les workers signalent leurs disjoncteurs à chaque battement ; un worker d’une version antérieure n’en signale aucun.",
  circuit: "Disjoncteur",
  state: "État",
  workers: "Workers non fermés",
  workersOf: "{notClosed} sur {total}",
  failures: "Échecs, dernière minute",
  opened: "Ouverture",
  states: {
    closed: "Fermé",
    half_open: "Nouvel essai",
    open: "Ouvert",
  },
  providers: {
    meta: "Meta (WhatsApp, Messenger, Instagram)",
    telegram: "Bots Telegram",
    platform_bot: "Bot de la plateforme",
    twilio_sms: "Envoi de SMS (Twilio)",
    smtp: "Courriel (SMTP)",
    flitt: "Paiements (Flitt)",
    stripe: "Paiements (Stripe)",
    elevenlabs: "Voix (ElevenLabs)",
    web_push: "Notifications web push",
    google_calendar: "Google Calendar",
    cal_com: "Système de réservation (Cal.com)",
    twilio_numbers: "Numéros de téléphone (Twilio)",
  },
};
