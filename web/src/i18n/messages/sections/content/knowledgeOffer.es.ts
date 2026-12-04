/** `knowledgeOffer.*` in Spanish: services, rooms and seasonal rates (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { knowledgeOfferEn } from "./knowledgeOffer.en";

export const knowledgeOfferEs: Translation<typeof knowledgeOfferEn> = {
  offer: {
    nightlyPrice: "Tarifa por noche, {currency}",
    nightlyPriceHint: "Las noches fuera de cualquier temporada cuestan esto. Déjalo vacío si depende de algo.",
    durationHint: "De 5 a 720 minutos: una reserva dura este tiempo.",
    buffer: "Pausa después, min",
    bufferHint: "Quien lo hace queda ocupado este tiempo después (limpieza, preparación).",
    performers: "Quién lo hace",
    performersHint: "Solo se ofrecen estas personas. Si no marcas a nadie, puede hacerlo cualquiera que no esté ligado a un servicio concreto.",
    rooms: "Habitaciones de este tipo",
    roomsHint: "Una estadía de este tipo se reserva en una de estas habitaciones. Si no marcas ninguna, sirve cualquier habitación que se reserve por noche.",
    noResources: "Todavía no hay a quién elegir: primero agrega las personas o los lugares que se reservan por tiempo.",
    noRooms: "Todavía no hay habitaciones que se reserven por noche: agrégalas primero.",
    toResources: "Abrir Recursos y horarios",
    resourceOff: "desactivado",
    filter: "Buscar por nombre",
    noMatches: "Nadie coincide con “{query}”",
    selectedCount: { one: "{count} elegido", other: "{count} elegidos" },
    seasons: "Tarifas de temporada",
    seasonsHint: "Una noche dentro de una temporada cuesta su tarifa, todos los años. Una temporada puede pasar por Año Nuevo; las temporadas no pueden superponerse.",
    addSeason: "Agregar una temporada",
    seasonTitle: "Temporada {number}",
    seasonName: "Nombre",
    seasonNamePlaceholder: "Por ejemplo: Verano",
    from: "Desde",
    to: "Hasta",
    day: "Día",
    month: "Mes",
    seasonRate: "Por noche, {currency}",
    removeSeason: "Quitar la temporada {number}",
    noSeasons: "Sin temporadas: cada noche cuesta la tarifa por noche.",
    performedBy: "Con {names}",
    roomsList: "Habitaciones: {names}",
    breakValue: "+{count} min de pausa",
    perNight: "{price} por noche",
    seasonsValue: { one: "{count} temporada", other: "{count} temporadas" },
    errors: {
      bufferRange: "De 0 a 240 minutos",
      seasonDate: "Ese mes no tiene ese día",
      seasonOverlap: "Las temporadas {first} y {second} comparten días: una noche debe tener una sola tarifa.",
      tooManySeasons: { one: "Como máximo {count} temporada", other: "Como máximo {count} temporadas" },
    },
  },
};
