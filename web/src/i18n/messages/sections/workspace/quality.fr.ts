/** `quality.*` texts of production quality (the nightly judge's scores), in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { qualityEn } from "./quality.en";

export const qualityFr: Translation<typeof qualityEn> = {
  admin: {
    title: "Qualité des conversations, 30 jours",
    description: "Chaque nuit, un évaluateur IA note un petit échantillon de vraies conversations sur les cinq critères de vérification. Des notes uniquement, aucun texte de client.",
    empty: "Aucune conversation n’a été évaluée au cours des 30 derniers jours.",
    average: "Moyenne, 30 jours",
    lastWeek: "7 derniers jours",
    previousWeek: "7 jours précédents : {score}",
    judged: "Conversations évaluées",
    dropping: "En baisse de {percent} %",
    droppingNote: "La dernière semaine a obtenu une note inférieure de {percent} % à la semaine précédente. Ouvrez ci-dessous les conversations les moins bien notées et la dernière mise à jour du client.",
    scoreValue: "{score}/5",
    trendLabel: "Note moyenne par jour, 30 derniers jours",
    noScoresDay: "{date} : non évalué",
    dayValue: "{date} : {score}/5 sur {count}",
    showTable: "Afficher sous forme de tableau",
    day: "Jour",
    count: "Évaluées",
    lowestTitle: "Conversations les moins bien notées",
    lowestCaption: "Les cinq notes les plus basses des 30 jours",
    judgedAt: "Évaluée",
    channel: "Canal",
    language: "Langue",
    score: "Note",
    weak: "Points faibles",
    noWeak: "Aucun sous 4",
  },
  conversation: {
    title: "Note de l’évaluateur IA",
    description: "Cette conversation faisait partie de l’échantillon qualité de la nuit.",
    judgedAt: "Évaluée {date}",
    notes: "Remarques",
  },
};
