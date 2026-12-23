/** `coachMarks.*` texts of the one-time tips, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { coachMarksEn } from "./coachMarks.en";

export const coachMarksFr: Translation<typeof coachMarksEn> = {
  label: "Astuce",
  gotIt: "Compris",
  readGuide: "Lire le guide",
  inbox: {
    title: "La boîte de réception de votre équipe",
    body: "Les conversations qui ont besoin d’une personne passent en premier. Ouvrez-en une pour répondre, la confier à un collègue ou laisser une note visible seulement par l’équipe.",
  },
  assistant: {
    title: "Essayez d’abord votre assistant ici",
    body: "Écrivez comme le ferait un client. Ce que vous apprenez à l’assistant apparaît ici avant que les clients ne le reçoivent.",
  },
  channels: {
    title: "Connectez les canaux où vos clients écrivent",
    body: "Commencez par le canal que vos clients utilisent le plus. Chaque carte indique s’il fonctionne et quand le dernier message est arrivé.",
  },
};
