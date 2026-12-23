/** `assistantControls.*` texts of Settings → General's assistant controls card, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantControlsEn } from "./assistantControls.en";

export const assistantControlsRu: Translation<typeof assistantControlsEn> = {
  title: "Управление помощником",
  description: "Сразу остановите помощника, если он ведёт себя не так: изменение действует со следующего сообщения.",
  handOver: {
    label: "Передавать всех клиентов команде",
    hint: "Новые сообщения ждут вашу команду во входящих, а звонки уходят на номер переадресации.",
  },
  actions: {
    title: "Что может делать помощник",
    hint: "Выключенное действие помощник не выполняет: вместо этого он принимает заявку или передаёт клиента коллеге.",
    allOn: "Все включены",
    someOff: "Часть выключена",
    create_booking: "Создавать записи",
    reschedule_booking: "Переносить записи",
    cancel_booking: "Отменять записи",
    join_waitlist: "Добавлять клиентов в лист ожидания",
    create_lead: "Принимать заявки и заказы",
    send_link: "Отправлять ссылки",
    send_payment_link: "Отправлять ссылки на предоплату",
  },
  ownerOnly: "Изменить это могут только владельцы.",
  handedOver: "Теперь все клиенты уходят вашей команде",
  resumed: "Помощник снова отвечает сам",
  actionOff: "Действие выключено",
  actionOn: "Действие включено",
};
