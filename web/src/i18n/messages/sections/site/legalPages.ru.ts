/** `legalPages.*` texts of the public legal and contact pages, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { legalPagesEn } from "./legalPages.en";

export const legalPagesRu: Translation<typeof legalPagesEn> = {
  nav: {
    terms: "Условия обслуживания",
    privacy: "Политика конфиденциальности",
    dpa: "Соглашение об обработке данных",
    security: "Безопасность",
    contact: "Контакты",
  },
  descriptions: {
    terms: "Условия, на которых компании пользуются платформой AI-помощников: сервис, оплата, пробный период, ответственность и прекращение соглашения.",
    privacy: "Какие персональные данные владельцев бизнеса и их команды обрабатывает платформа, зачем, как долго и как воспользоваться своими правами.",
    dpa: "Соглашение об обработке данных, которое каждый бизнес принимает перед запуском: как данные клиентов обрабатываются от его имени и какими субобработчиками.",
    security: "Как платформа защищает данные: шифрование, контроль доступа, резервные копии, мониторинг и как сообщить об уязвимости.",
    contact: "Кто предоставляет платформу AI-помощников и как связаться с человеком: каналы поддержки и данные оператора.",
  },
  footerLabel: "Правовая информация и контакты",
  draftTitle: "Черновик",
  draftText: "Этот текст ещё не проверен юристом, а поля в квадратных скобках ещё не заполнены. Он опубликован, чтобы вы могли прочитать, что будет предлагать сервис; в нынешнем виде он ещё не действует.",
  document: {
    upcoming: "Новая версия вступает в силу {date}; она уже опубликована.",
    otherLanguage: "Этот текст пока недоступен на вашем языке; он показан на языке: {language}.",
    // A translated text: the English one binds (the DPA is accepted in English).
    translation: {
      title: "Перевод для удобства",
      text: "Этот перевод предоставлен только для удобства. Юридическую силу имеет английская версия; при любых расхождениях действует она.",
      englishLink: "Читать английскую версию",
      showEnglish: "Показать английскую версию",
      showTranslation: "Показать перевод",
    },
  },
  unavailable: "Сейчас не удалось загрузить текст. Попробуйте позже.",
  dpaLead: "Каждый бизнес на платформе принимает это соглашение в своём кабинете перед запуском; в нём описано, как данные клиентов обрабатываются от имени бизнеса.",
  related: "Другие документы",
  contactTitle: "Контакты",
  contactLead: "Кто предоставляет сервис и как связаться с человеком.",
  // The operator line of every public page's footer and the top of the Terms and the Privacy Policy
  // ({name}, {id}, {address}: the registry's wording, never translated; src/lib/publicSite/operator.ts).
  operatorNotice: {
    title: "Оператор сервиса",
    operatedBy: "Оператор {app} — индивидуальный предприниматель {name} (Грузия), ID {id}.",
    address: "Юридический адрес: {address}.",
    contact: "Контакт:",
    stripePayers:
      "Клиенты, которые платят через Stripe (США, Европейский союз и Израиль), заключают договор с {name} как с индивидуальным предпринимателем (sole proprietor) в США: он получает их платежи и выставляет им счета.",
  },
  operatorTitle: "Оператор",
  legalName: "Наименование",
  address: "Адрес",
  taxId: "Налоговый номер",
  country: "Страна",
  email: "Эл. почта",
  operatorMissing: "Адрес и регистрационные данные оператора будут опубликованы здесь до того, как сервис откроется для клиентов.",
  supportTitle: "Напишите нам",
  supportWhatsApp: "WhatsApp",
  supportTelegram: "Telegram",
  supportEmail: "Эл. почта",
  supportMissing: "Контакты поддержки появятся здесь до того, как сервис откроется для клиентов.",
  securityReportTitle: "Нашли уязвимость?",
  securityReportText: "Сообщите о ней конфиденциально — как это сделать, описано в нашем security.txt.",
  securityReportLink: "Открыть правила для исследователей безопасности",
};
