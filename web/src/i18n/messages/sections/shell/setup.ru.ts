/** `setup.*` texts of creating the assistant before it exists, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { setupEn } from "./setup.en";

export const setupRu: Translation<typeof setupEn> = {
  navEntry: "Создать AI-помощника",
  navEntryHint: "Шаг за шагом, около 20 минут",
  eyebrow: "{business}",
  title: "Создадим вашего AI-помощника",
  description:
    "Расскажите о своём бизнесе в несколько простых шагов. Мы подготовим помощника, который днём и ночью отвечает вашим клиентам, записывает их и зовёт вас, когда нужен человек.",
  start: "Создать AI-помощника",
  continue: "Продолжить создание",
  progress: {
    one: "Выполнено {done} из {total} шага",
    few: "Выполнено {done} из {total} шагов",
    many: "Выполнено {done} из {total} шагов",
    other: "Выполнено {done} из {total} шага",
  },
  duration: "Около 20 минут. Можно прерваться и вернуться в любое время.",
  stagesLabel: "Как это устроено",
  stages: {
    business: {
      title: "Расскажите о бизнесе",
      description: "Контакты, часы работы и что вы предлагаете.",
    },
    rules: {
      title: "Научите его своим правилам",
      description: "Записи, ответы на частые вопросы и когда звать вас.",
    },
    meet: {
      title: "Познакомьтесь с помощником",
      description: "Попробуйте его в чате, а потом включите для клиентов.",
    },
  },
  staffTitle: "Помощник создаётся",
  staffDescription:
    "Владелец заведения «{business}» настраивает его. Разговоры, записи и заявки появятся здесь, как только он будет готов.",
};
