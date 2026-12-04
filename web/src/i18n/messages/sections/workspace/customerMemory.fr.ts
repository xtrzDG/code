/** `customerMemory.*` texts of Settings → General's customer memory card, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { customerMemoryEn } from "./customerMemory.en";

export const customerMemoryFr: Translation<typeof customerMemoryEn> = {
  title: "Mémoire des clients",
  description:
    "L’assistant reconnaît les clients qui reviennent : il les salue, connaît leurs réservations à venir et leurs demandes en cours, et se souvient du sujet de leurs conversations précédentes.",
  remember: {
    label: "Se souvenir des clients qui reviennent",
    hint: "Deux heures après la fin d’une conversation, un court résumé en est enregistré. Si c’est désactivé, aucun résumé n’est rédigé et chaque conversation repart de zéro.",
  },
  notes: {
    label: "Partager les notes de l’équipe avec l’assistant",
    hint: "Les notes internes sur les dernières conversations du client rejoignent la mémoire. L’assistant ne les cite jamais au client.",
    needsMemory: "Activez d’abord la mémoire des clients.",
  },
  remembers: {
    title: "Ce dont l’assistant se souvient",
    visits: "La fréquence à laquelle le client a écrit et sa dernière venue",
    summaries: "Le sujet de ses trois dernières conversations",
    bookings: "Ses réservations à venir et les demandes que votre équipe n’a pas clôturées",
  },
  bookingsQuestion:
    "Sur n’importe quel canal, les clients peuvent aussi demander « À quelle heure est ma réservation ? » : l’assistant consulte leurs propres réservations.",
  privacy:
    "La mémoire n’est jamais transmise à un autre établissement. Effacer les données d’un client dans Paramètres → Confidentialité efface aussi ce dont l’assistant se souvenait à son sujet.",
  ownerOnly: "Seuls les propriétaires peuvent modifier ce paramètre.",
  turnedOn: "L’assistant se souvient des clients qui reviennent",
  turnedOff: "La mémoire des clients est désactivée",
  notesShared: "L’assistant lit désormais les notes de l’équipe",
  notesHidden: "Les notes de l’équipe restent au sein de l’équipe",
};
