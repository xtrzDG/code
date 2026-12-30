/** `metaConnect.*` texts of "Continue with Facebook" for WhatsApp, Instagram and Messenger, in Russian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { metaConnectEn } from "./metaConnect.en";

export const metaConnectRu: Translation<typeof metaConnectEn> = {
  testMessage: "Отправить тестовое сообщение",
  testHint: "Отправь сообщение из своего WhatsApp и проверь ответ в том же чате.",
  testMissingNumber: "Подключи WhatsApp снова, чтобы получить публичный номер для проверки.",
  continue: "Продолжить с Facebook",
  intro: {
    whatsapp:
      "Войдите через Facebook, затем в окне Facebook выберите или создайте аккаунт WhatsApp Business и номер. Номер мы подключим сами.",
    instagram:
      "Войдите через Facebook и выберите страницу, с которой связан ваш профессиональный аккаунт Instagram. Подключим мы сами.",
    messenger: "Войдите через Facebook и выберите страницу, на чаты Messenger которой будет отвечать помощник.",
  },
  orManual: "Уже есть ID и ключ? Их можно ввести и вручную.",
  preparing: "Готовим Facebook…",
  starting: "Запускаем…",
  openWindow: "Открыть окно Facebook",
  openHint: "Браузер ждёт вашего нажатия: вход в Facebook откроется в новом окне.",
  waiting: "Завершите вход в окне Facebook. Это окно подождёт.",
  finishing: "Подключаем…",
  notices: {
    cancelled: "Окно Facebook закрылось раньше времени. Попробуйте снова, когда будете готовы.",
    failed: "Facebook не смог завершить подключение. Попробуйте снова или введите данные вручную.",
    unavailable:
      "Вход через Facebook не загрузился (его может блокировать блокировщик рекламы или расширение для приватности). Попробуйте позже или введите данные вручную.",
  },
  pages: {
    title: "Выберите страницу",
    hint: "Страницы, которыми вы управляете в Facebook.",
    instagramHint: "Подключить Instagram можно только через страницу, связанную с профессиональным аккаунтом Instagram.",
    none: "Facebook не показывает страниц, которыми вы управляете. Начните заново и отметьте страницу своего бизнеса в окне Facebook.",
    instagram: "Instagram: @{username}",
    instagramNoName: "Аккаунт Instagram связан",
    noInstagram: "Аккаунт Instagram не связан",
    connect: "Подключить эту страницу",
    connecting: "Подключаем…",
  },
  refusals: {
    meta_link_expired: "Этот вход через Facebook завершился. Начните заново.",
    meta_not_configured: "Вход через Facebook сейчас недоступен. Введите данные вручную.",
    meta_permission_missing:
      "Facebook выдал не все нужные разрешения. Начните заново и оставьте все флажки отмеченными.",
    whatsapp_account_missing:
      "Facebook не вернул аккаунт WhatsApp Business. Начните заново и выберите или создайте его.",
    whatsapp_number_missing: "У этого аккаунта WhatsApp Business ещё нет номера телефона. Добавьте его в окне Facebook.",
    whatsapp_pin_mismatch:
      "На этом номере включена двухшаговая проверка с другим PIN-кодом. Отключите её в WhatsApp Manager и попробуйте снова.",
    meta_page_not_found: "Facebook не дал доступа к этой странице. Начните заново и отметьте её в окне Facebook.",
    instagram_account_missing:
      "С этой страницей не связан профессиональный аккаунт Instagram. Свяжите его в настройках Instagram или выберите другую страницу.",
  },
  commentReplies: {
    title: "Ответы на комментарии",
    toggle: "Отвечать в Direct на комментарии с ключевым словом",
    description:
      "Когда кто-то пишет одно из ваших ключевых слов в комментарии под постом, помощник отправляет ему одно сообщение в Direct. Не больше одного в день каждому человеку и не больше 60 в час.",
    summaryOn: "Включено для: {keywords}",
    summaryOff: "Выключено",
    keywords: "Ключевые слова",
    keywordsHint: "Слово или короткая фраза; нажимайте Enter после каждого. До 20.",
    keywordInput: "Новое ключевое слово",
    addKeyword: "Добавить",
    removeKeyword: "Удалить «{keyword}»",
    replyText: "Сообщение в Direct",
    replyHint: "До 1000 символов. Клиент может ответить, и помощник продолжит разговор.",
    save: "Сохранить",
    saving: "Сохраняем…",
    savedToast: "Ответы на комментарии сохранены",
    errors: {
      keywordsMissing: "Добавьте хотя бы одно ключевое слово",
      replyMissing: "Напишите сообщение",
      keyword: "До 50 символов, в одну строку",
      tooMany: "Не больше 20 ключевых слов",
    },
  },
  tunnel: {
    title: "WhatsApp, Instagram и Messenger",
    text: "Подключите их через свой аккаунт Facebook сейчас или позже на странице «Каналы».",
    connect: "Подключить {channel}",
    connected: "Подключено",
  },
};
