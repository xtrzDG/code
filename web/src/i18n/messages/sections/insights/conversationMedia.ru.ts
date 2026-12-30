/** `conversationMedia.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { conversationMediaEn } from "./conversationMedia.en";

export const conversationMediaRu: Translation<typeof conversationMediaEn> = {
  label: "Вложения",
  kinds: {
    audio: "Голосовое сообщение",
    image: "Фото",
    location: "Геопозиция",
    contact: "Контакт",
    sticker: "Стикер",
    file: "Файл",
  },
  voice: {
    transcript: "Расшифровка",
    play: "Воспроизвести",
    playLabel: "Воспроизвести голосовое сообщение",
    playerLabel: "Голосовое сообщение клиента",
    playerUnsupported: "Ваш браузер не может воспроизвести здесь аудио.",
    loading: "Загрузка…",
    missing: "Это голосовое сообщение больше недоступно: оно удалено по истечении срока хранения или вместе с данными клиента.",
    error: "Не удалось загрузить голосовое сообщение. Попробуйте через минуту.",
    retry: "Повторить",
  },
  photo: {
    alt: "Фото от клиента",
    altWithCaption: "Фото от клиента: {caption}",
    open: "Открыть фото",
    viewerTitle: "Фото от клиента",
    unavailable: "Не удалось показать фото: оно удалено или ваш сеанс завершился.",
  },
  place: {
    openMap: "Открыть на карте",
    openMapLabel: "Открыть на карте: {place} (в новой вкладке)",
    unnamed: "Отправленная геопозиция",
  },
  deleted: "Файл удалён по истечении срока хранения.",
  problems: {
    unsupported_kind: "Помощник не может это прочитать и попросил клиента написать текстом.",
    too_large: "Слишком большой файл: клиента попросили написать текстом.",
    too_long: "Слишком длинное для расшифровки: клиента попросили написать текстом.",
    unavailable: "В мессенджере этого файла уже не было: клиента попросили написать текстом.",
    unrecognized_format: "Помощник не читает такой формат: клиента попросили написать текстом.",
    not_understood: "Слова разобрать не удалось: клиента попросили написать текстом.",
  },
};
