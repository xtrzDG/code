import type { Messages } from "../translate";
import { documentsRu } from "./sections/documents/ru";
import { insightsRu } from "./sections/insights";
import { contentRu } from "./sections/content";
import { workspaceRu } from "./sections/workspace";
import { shellRu } from "./sections/shell";
import { setupFlowRu } from "./sections/setup";
import { assistantFlowRu } from "./sections/assistant";
import { securityFlowRu } from "./sections/security";
import { helpRu } from "./sections/help";
import { siteRu } from "./sections/site";
import { customersSectionRu } from "./sections/customers";
import { brandsSectionRu } from "./sections/brands";
import { referralsSectionRu } from "./sections/referrals";
import { growthSectionRu } from "./sections/growth";
import { nichesSectionRu } from "./sections/niches";
import { onboardingRu } from "./onboarding/ru";
import { landingRu } from "./landing/ru";

/**
 * Russian texts ("вы" for the owner): a draft awaiting a native speaker's
 * review (config.ts, NEEDS_REVIEW_LOCALES). Keys as in en.ts.
 */
export const ru: Messages = {
  common: {
    appName: "Assistant Workshop",
    tagline: "Ваш AI-помощник для общения с клиентами",
    save: "Сохранить",
    saving: "Сохраняем…",
    saved: "Сохранено",
    cancel: "Отмена",
    close: "Закрыть",
    retry: "Повторить",
    loading: "Загрузка…",
    edit: "Изменить",
    delete: "Удалить",
    done: "Готово",
    yes: "Да",
    no: "Нет",
    optional: "необязательно",
    select: "Выберите…",
    search: "Поиск",
    requestId: "ID запроса: {id}",
    typeToConfirm: "Введите {text} для подтверждения",
    undo: "Отменить",
    deliveryProblem: "Не удалось отправить. Если это повторяется, напишите в поддержку.",
  },
  language: {
    label: "Язык интерфейса",
  },
  theme: {
    label: "Тема",
    dark: "Тёмная",
    light: "Светлая",
    system: "Как в системе",
  },
  nav: {
    mainNavigation: "Основная навигация",
    skipToContent: "Перейти к содержимому",
    allBusinesses: "Все заведения",
    bookings: "Записи",
    knowledge: "Знания",
    channels: "Каналы",
    admin: "Платформа",
  },
  shell: {
    switchBusiness: "Сменить заведение",
    signedInAs: "Вы вошли как {name}",
    signOut: "Выйти",
    signingOut: "Выходим…",
    platformAdmin: "Администратор платформы",
  },
  auth: {
    aboutLink: "Что умеет помощник →",
    title: "Вход",
    subtitle: "Введите номер телефона или e-mail, и мы пришлём код. Впервые у нас? Аккаунт создастся автоматически.",
    methodLabel: "Войти через",
    methodPhone: "Телефон",
    methodEmail: "Эл. почта",
    country: "Страна",
    phone: "Номер телефона",
    phoneWithCountry: "Выберите страну или введите полный номер с международным кодом.",
    phonePlaceholder: "Номер без кода страны",
    phoneHint: "Подойдёт любой формат: с +{code} или без.",
    email: "Эл. почта",
    emailPlaceholder: "you@example.com",
    sendCode: "Получить код",
    sendingCode: "Отправляем…",
    codeTitle: "Введите код",
    codeSentTo: {
      email: "Мы отправили 6-значный код на {destination} по e-mail.",
      sms: "Мы отправили 6-значный код на {destination} по SMS.",
      whatsapp: "Мы отправили 6-значный код на {destination} в WhatsApp.",
      telegram: "Мы отправили 6-значный код на {destination} в Telegram.",
    },
    code: "Код",
    codeHint: "Код действует {minutes} мин.",
    verify: "Войти",
    verifying: "Проверяем…",
    resendIn: "Новый код можно запросить через {seconds} с",
    resend: "Отправить новый код",
    codeResent: "Новый код уже в пути",
    sendByChannelInstead: "Код не пришёл? Отправить через {channel}",
    changeDestination: "Указать другой номер или e-mail",
    sessionExpired: "Сеанс завершён. Войдите снова.",
    countryUnavailable: "недоступно",
    botCheck: {
      title: "Ещё один шаг",
      hint: "Подтвердите, что вы не робот, и мы сразу отправим код.",
      failed: "Проверка не пройдена. Попробуйте ещё раз.",
      unavailable: "Не удалось загрузить проверку. Проверьте подключение или отключите блокировщики контента, затем обновите страницу.",
    },
    deliveryChannels: {
      sms: "SMS",
      whatsapp: "WhatsApp",
      telegram: "Telegram",
      email: "эл. почту",
    },
    errors: {
      phoneRequired: "Введите номер телефона",
      phoneInvalid: "Это не похоже на номер телефона",
      emailInvalid: "Введите правильный адрес e-mail",
      codeInvalid: "Введите 6 цифр из сообщения",
      wrongCode: "Код неверный или устарел. Проверьте его или запросите новый.",
      tooManyAttempts: "Слишком много попыток. Подождите немного и запросите новый код.",
      resendTooSoon: "Код только что отправлен. Подождите 30 секунд, прежде чем запрашивать новый.",
      countryRestricted: "Регистрация в этой стране недоступна. Вы можете войти по e-mail.",
      cannotReceive: "На этот номер нельзя получить код. Укажите мобильный номер или войдите по e-mail.",
    },
  },
  businesses: {
    title: "Ваши заведения",
    subtitle: "У каждого заведения свой помощник, своя анкета и свои каналы.",
    emptyTitle: "Заведений пока нет",
    emptyDescription: "Создайте первое заведение: выберите сферу и страну, остальное мы настроим сами.",
    name: "Название заведения",
    role: {
      owner: "Владелец",
      staff: "Сотрудник",
      agency: "Агентство",
    },
    status: {
      onboarding: "Заполняется анкета",
      testing: "Настройка",
      live: "Работает",
      paused: "На паузе",
    },
  },
  pages: {
    bookings: { description: "Записи и их статусы; можно добавить запись вручную." },
    knowledge: { description: "Меню, услуги, цены и ответы; вопросы клиентов, на которые не нашлось ответа." },
    channels: { description: "Мессенджеры, переадресация звонков и чат на сайте." },
    billing: { description: "Тариф, расход пакета, счета и оплата." },
    admin: { title: "Платформа", description: "Все клиенты: состояние, расход и маржа." },
  },
  ...onboardingRu,
  ...landingRu,
  errors: {
    title: "Что-то пошло не так",
    description: "Попробуйте ещё раз. Если ошибка повторяется, пришлите нам ID запроса.",
    notFoundTitle: "Страница не найдена",
    notFoundDescription: "Такой страницы нет, или у вас нет к ней доступа.",
    backHome: "К моим заведениям",
    twoFactorRequired:
      "Одно из заведений требует от команды входа через приложение-аутентификатор. Подключите его в разделе «Аккаунт → Безопасность», войдите снова и повторите попытку.",
    platformBrake: {
      paused: "Платформа временно приостановила работу AI для всех помощников. Ничего не запущено; попробуйте позже.",
      budgetStop:
        "Платформа остановила работу AI для всех помощников до конца дня. Ничего не запущено; попробуйте позже.",
      held: "Платформа временно ограничила работу AI для всех помощников. Попробуйте позже.",
    },
    codes: {
      not_found: "Не найдено, или у вас нет доступа.",
      validation_failed: "Проверьте введённые данные.",
      conflict: "Это противоречит текущему состоянию. Обновите страницу и попробуйте ещё раз.",
      authentication_required: "Войдите снова.",
      access_denied: "У вас нет прав на это действие.",
      rate_limited: "Слишком много попыток. Подождите немного и попробуйте снова.",
      payload_too_large: "Слишком большой объём для отправки. Выберите файл поменьше или сократите текст.",
      external_service_error: "Внешний сервис не отвечает. Попробуйте через минуту.",
      internal_error: "Ошибка сервера. Мы уже знаем о ней.",
      backend_unavailable: "Сервер недоступен. Проверьте подключение и попробуйте ещё раз.",
      network_error: "Нет соединения. Проверьте интернет и попробуйте ещё раз.",
      forbidden_origin: "Запрос заблокирован из соображений безопасности. Обновите страницу.",
      unknown_error: "Что-то пошло не так. Попробуйте ещё раз.",
    },
  },
  validation: {
    required: "Заполните это поле",
    url: "Введите полную ссылку, начиная с https://",
    number: "Введите число",
    positive: "Введите число больше нуля",
    wholeNumber: "Введите целое число",
    durationRange: "Введите от 5 до 720 минут",
    time: "Введите время в формате ЧЧ:ММ",
    tooLong: "Текст слишком длинный",
    hoursOverlap: "Интервалы этого дня пересекаются",
  },
  ...insightsRu,
  ...contentRu,
  ...workspaceRu,
  ...shellRu,
  ...setupFlowRu,
  ...assistantFlowRu,
  ...securityFlowRu,
  ...documentsRu,
  ...helpRu,
  ...siteRu,
  ...customersSectionRu,
  ...referralsSectionRu,
  ...brandsSectionRu,
  ...growthSectionRu,
  ...nichesSectionRu,
};
