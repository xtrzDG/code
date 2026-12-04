import type { Translation } from "../../translate";
import type { onboardingEn } from "./en";
import { profileEditRu } from "./profileEdit.ru";

/** Texts of the business profile in Russian (a draft awaiting a native speaker's review). Keys as in en.ts. */
export const onboardingRu: Translation<typeof onboardingEn> = {
  onboarding: {
    choose: "Выберите…",
    gaps: {
      times: { one: "{count} раз", few: "{count} раза", many: "{count} раз", other: "{count} раза" },
      notReady: {
        one: "Не хватает {count} обязательного пункта",
        few: "Не хватает {count} обязательных пунктов",
        many: "Не хватает {count} обязательных пунктов",
        other: "Не хватает {count} обязательного пункта",
      },
    },
    week: {
      closed: "Выходной",
      opens: "Открытие",
      closes: "Закрытие",
      addInterval: "Добавить перерыв или вторую смену",
      removeInterval: "Удалить интервал",
      overnight: "до {time} следующего дня",
      roundTheClock: "Круглосуточно",
      copyToAll: "Скопировать понедельник на все дни",
    },
    offer: {
      kinds: {
        faq: "Вопрос и ответ",
        policy: "Правило",
        menu_item: "Блюдо из меню",
        service: "Услуга",
        room_type: "Тип номера",
        package: "Пакет",
        vehicle: "Транспорт",
        product: "Товар",
      },
    },
    booking: {
      noBookings: "В вашей сфере записи не ведутся: помощник собирает заявки и передаёт их менеджеру.",
      resourceKinds: {
        table: "Столик",
        room: "Номер",
        staff: "Специалист",
        arena: "Площадка или зал",
        bay: "Рабочий пост",
        vehicle: "Транспорт",
        slot: "Временной слот",
      },
    },
    resources: {
      namePlaceholder: "Например: Площадка 1",
    },
  },
  profileEdit: profileEditRu,
};
