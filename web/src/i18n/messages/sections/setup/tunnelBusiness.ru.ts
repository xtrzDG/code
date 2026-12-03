/** `tunnelBusiness.*` texts of the tunnel's first two steps, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { tunnelBusinessEn } from "./tunnelBusiness.en";

export const tunnelBusinessRu: Translation<typeof tunnelBusinessEn> = {
  business: {
    title: "Как называется ваш бизнес?",
    text: "Мы создадим помощника, который будет отвечать вашим клиентам вместо вас днём и ночью.",
    name: "Название заведения",
    namePlaceholder: "Например, кофейня «Утро»",
    kindTitle: "Чем вы занимаетесь?",
    kindHint: "Выберите самый близкий вариант. От него зависит, что помощник спрашивает, на что записывает и что знает.",
    kindFixed: "Вы выбрали это при создании помощника; изменить нельзя.",
    legalReview: "Бизнес такого вида проходит короткую юридическую проверку, прежде чем помощник начнёт работать.",
    detailsTitle: "Ещё одно, о чём клиенты спрашивают всегда",
    errors: {
      name: "Напишите название заведения.",
      kind: "Выберите, чем занимается ваш бизнес.",
    },
  },
  place: {
    title: "Где вы находитесь?",
    text: "Страна определяет валюту, часовой пояс и языки ваших клиентов. Мы заполнили всё, что смогли.",
    country: "Страна",
    countryHint: "Цены в {currency}",
    countryFixed: "Страну нельзя изменить после создания помощника.",
    city: "Город",
    cityPlaceholder: "Например, Казань",
    address: "Адрес",
    addressPlaceholder: "Улица и номер дома",
    addressHint: "Помощник объясняет клиентам, как вас найти.",
    addressOptional: "необязательно",
    languages: "На каких языках пишут ваши клиенты",
    languagesHint: "Помощник отвечает каждому клиенту на его языке — из этих.",
    defaultLanguage: "Язык первого приветствия",
    timezone: "Часовой пояс",
    creating: "Создаём вашего помощника…",
    errors: {
      country: "Выберите свою страну.",
      city: "Укажите город: так клиенты и помощник будут знать, где вы.",
      languages: "Выберите хотя бы один язык.",
      address: "Укажите адрес: клиентам он нужен, чтобы вас найти.",
      restricted: "В этой стране создать заведение нельзя.",
    },
  },
};
