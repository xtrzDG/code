/** `quality.*` texts of production quality (the nightly judge's scores), in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { qualityEn } from "./quality.en";

export const qualityEs: Translation<typeof qualityEn> = {
  admin: {
    title: "Calidad de las conversaciones, 30 días",
    description: "Cada noche, un evaluador de IA puntúa una pequeña muestra de conversaciones reales según los cinco criterios de verificación. Solo puntuaciones, sin texto de los clientes.",
    empty: "No se evaluó ninguna conversación en los últimos 30 días.",
    average: "Media, 30 días",
    lastWeek: "Últimos 7 días",
    previousWeek: "7 días antes: {score}",
    judged: "Conversaciones evaluadas",
    dropping: "Bajó un {percent}%",
    droppingNote: "La última semana obtuvo una puntuación un {percent}% más baja que la anterior. Abre abajo las conversaciones con menor puntuación y la última actualización del cliente.",
    scoreValue: "{score} / 5",
    trendLabel: "Puntuación media por día, últimos 30 días",
    noScoresDay: "{date}: sin evaluar",
    dayValue: "{date}: {score} / 5 en {count}",
    showTable: "Mostrar como tabla",
    day: "Día",
    count: "Evaluadas",
    lowestTitle: "Conversaciones con menor puntuación",
    lowestCaption: "Las cinco puntuaciones más bajas de los 30 días",
    judgedAt: "Evaluada",
    channel: "Canal",
    language: "Idioma",
    score: "Puntuación",
    weak: "Puntos débiles",
    noWeak: "Ninguno por debajo de 4",
  },
  conversation: {
    title: "Puntuación del evaluador de IA",
    description: "Esta conversación estaba en la muestra nocturna de calidad.",
    judgedAt: "Evaluada el {date}",
    notes: "Notas",
  },
};
