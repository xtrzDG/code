/** `knowledgeOffer.*` in French: services, rooms and seasonal rates (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { knowledgeOfferEn } from "./knowledgeOffer.en";

export const knowledgeOfferFr: Translation<typeof knowledgeOfferEn> = {
  offer: {
    nightlyPrice: "Tarif par nuit, {currency}",
    nightlyPriceHint: "Les nuits hors saison coûtent ce montant. Laissez vide si cela dépend de quelque chose.",
    durationHint: "De 5 à 720 minutes : c’est la durée d’une réservation.",
    buffer: "Pause après, min",
    bufferHint: "La personne qui l’assure reste occupée pendant ce temps après coup (nettoyage, préparation).",
    performers: "Qui l’assure",
    performersHint: "Seules ces personnes sont proposées. Aucune cochée : toute personne non rattachée à une prestation précise peut l’assurer.",
    rooms: "Chambres de ce type",
    roomsHint: "Un séjour de ce type se réserve dans l’une de ces chambres. Aucune cochée : n’importe quelle chambre réservée à la nuit.",
    noResources: "Personne à choisir pour l’instant : ajoutez d’abord les personnes ou les places réservées à l’heure.",
    noRooms: "Aucune chambre réservée à la nuit pour l’instant : ajoutez-les d’abord.",
    toResources: "Ouvrir « Ressources et horaires »",
    resourceOff: "désactivée",
    filter: "Chercher par nom",
    noMatches: "Aucun résultat pour « {query} »",
    selectedCount: { one: "{count} choisi", other: "{count} choisis" },
    seasons: "Tarifs saisonniers",
    seasonsHint: "Une nuit comprise dans une saison coûte le tarif de cette saison, chaque année. Une saison peut chevaucher le Nouvel An ; les saisons ne peuvent pas se chevaucher entre elles.",
    addSeason: "Ajouter une saison",
    seasonTitle: "Saison {number}",
    seasonName: "Nom",
    seasonNamePlaceholder: "Par exemple : Été",
    from: "Du",
    to: "Au",
    day: "Jour",
    month: "Mois",
    seasonRate: "Par nuit, {currency}",
    removeSeason: "Supprimer la saison {number}",
    noSeasons: "Aucune saison : chaque nuit coûte le tarif par nuit.",
    performedBy: "Avec {names}",
    roomsList: "Chambres : {names}",
    breakValue: "+{count} min de pause",
    perNight: "{price} la nuit",
    seasonsValue: { one: "{count} saison", other: "{count} saisons" },
    errors: {
      bufferRange: "De 0 à 240 minutes",
      seasonDate: "Ce mois n’a pas ce jour",
      seasonOverlap: "Les saisons {first} et {second} ont des jours en commun : une nuit doit avoir un seul tarif.",
      tooManySeasons: { one: "{count} saison au maximum", other: "{count} saisons au maximum" },
    },
  },
};
