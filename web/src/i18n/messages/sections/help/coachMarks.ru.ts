/** `coachMarks.*` texts of the one-time tips, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { coachMarksEn } from "./coachMarks.en";

export const coachMarksRu: Translation<typeof coachMarksEn> = {
  label: "Подсказка",
  gotIt: "Понятно",
  readGuide: "Читать инструкцию",
  inbox: {
    title: "Входящие вашей команды",
    body: "Сначала идут разговоры, где нужен человек. Откройте разговор, чтобы ответить, передать его коллеге или оставить заметку, которую видит только команда.",
  },
  assistant: {
    title: "Сначала попробуйте помощника здесь",
    body: "Пишите так, как написал бы клиент. Всё, чему вы учите помощника, появляется здесь раньше, чем у клиентов.",
  },
  channels: {
    title: "Подключите каналы, где вам пишут клиенты",
    body: "Начните с канала, которым клиенты пользуются чаще всего. На каждой карточке видно, работает ли канал и когда пришло последнее сообщение.",
  },
};
