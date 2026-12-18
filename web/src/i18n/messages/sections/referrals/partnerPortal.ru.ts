/** `partnerPortal.*` in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { partnerPortalEn } from "./partnerPortal.en";

export const partnerPortalRu: Translation<typeof partnerPortalEn> = {
  title: "Кабинет партнёра",
  description: "Ваши ссылки, заведения, которые они привели, и сколько вы заработали.",
  rate: "Ваша комиссия: {rate} от каждого счёта, который оплачивают эти заведения, без учёта налогов.",
  paused: "Ваше партнёрство приостановлено: за новые платежи комиссия не начисляется, пока команда платформы его не возобновит.",
  legal: "Ваш договор и способ выплат согласуются с командой платформы.",
  links: {
    title: "Ваши ссылки",
    description: "Сделайте отдельную ссылку для каждого места, где вы ею делитесь: метка покажет, откуда пришли регистрации.",
    none: "Кодов пока нет: их добавляет команда платформы.",
    source: "Где вы делитесь ссылкой",
    sourcePlaceholder: "Instagram",
    sourceHint: "Необязательно. Латинские буквы, цифры, точки, дефисы и подчёркивания.",
    sourceInvalid: "Используйте только латинские буквы, цифры, точки, дефисы и подчёркивания.",
    code: "Код",
    qrLabel: "QR-код ссылки с кодом {code}",
    showQr: "QR-код",
    hideQr: "Скрыть QR-код",
  },
  totals: {
    title: "Комиссии",
    businesses: "Привлечено заведений",
    paying: "Уже оплатили",
    accrued: "К выплате",
    paid: "Выплачено",
  },
  businesses: {
    title: "Заведения, которые вы привели",
    empty: "Заведений пока нет. Поделитесь ссылкой, чтобы привести первое.",
    signedUp: "Регистрация",
    firstPaid: "Первый платёж",
    notYet: "Пока нет",
    unnamed: "Заведение",
  },
  commissions: {
    title: "Комиссия по счетам",
    empty: "Комиссий пока нет: они появятся, когда приведённое вами заведение заплатит.",
    base: "Счёт без налогов",
    status: "Статус",
    statuses: {
      accrued: "К выплате",
      paid: "Выплачено",
    },
  },
  showMore: "Показать ещё",
  loading: "Загрузка…",
};
