/** `knowledgeOffer.*` in Russian: services, rooms and seasonal rates (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { knowledgeOfferEn } from "./knowledgeOffer.en";

export const knowledgeOfferRu: Translation<typeof knowledgeOfferEn> = {
  offer: {
    nightlyPrice: "Цена за ночь, {currency}",
    nightlyPriceHint: "Столько стоят ночи вне сезонов. Оставьте пустым, если цена от чего-то зависит.",
    durationHint: "От 5 до 720 минут: столько длится запись.",
    buffer: "Перерыв после, мин",
    bufferHint: "Столько времени исполнитель остаётся занят после услуги (уборка, подготовка).",
    performers: "Кто выполняет",
    performersHint: "Для этой услуги предлагаются только они. Никто не отмечен — подойдёт любой, кто не закреплён за конкретной услугой.",
    rooms: "Номера этого типа",
    roomsHint: "Проживание этого типа бронируется в одном из этих номеров. Ничего не отмечено — подойдёт любой номер с посуточной бронью.",
    noResources: "Пока выбирать не из кого: сначала добавьте людей или места, на которые записывают по времени.",
    noRooms: "Номеров с посуточной бронью пока нет: сначала добавьте их.",
    toResources: "Открыть «Ресурсы и часы»",
    resourceOff: "выкл.",
    filter: "Найти по названию",
    noMatches: "По запросу «{query}» никого нет",
    selectedCount: {
      one: "Выбрано: {count}",
      few: "Выбрано: {count}",
      many: "Выбрано: {count}",
      other: "Выбрано: {count}",
    },
    seasons: "Сезонные цены",
    seasonsHint: "Ночь внутри сезона стоит по его цене, каждый год. Сезон может переходить через Новый год; сезоны не должны пересекаться.",
    addSeason: "Добавить сезон",
    seasonTitle: "Сезон {number}",
    seasonName: "Название",
    seasonNamePlaceholder: "Например: Лето",
    from: "С",
    to: "По",
    day: "День",
    month: "Месяц",
    seasonRate: "За ночь, {currency}",
    removeSeason: "Удалить сезон {number}",
    noSeasons: "Сезонов нет: каждая ночь стоит по обычной цене за ночь.",
    performedBy: "Исполнители: {names}",
    roomsList: "Номера: {names}",
    breakValue: "+{count} мин перерыв",
    perNight: "{price} за ночь",
    seasonsValue: {
      one: "{count} сезон",
      few: "{count} сезона",
      many: "{count} сезонов",
      other: "{count} сезона",
    },
    errors: {
      bufferRange: "От 0 до 240 минут",
      seasonDate: "В этом месяце нет такого дня",
      seasonOverlap: "У сезонов {first} и {second} есть общие дни: у ночи должна быть одна цена.",
      tooManySeasons: {
        one: "Не больше {count} сезона",
        few: "Не больше {count} сезонов",
        many: "Не больше {count} сезонов",
        other: "Не больше {count} сезона",
      },
    },
  },
};
