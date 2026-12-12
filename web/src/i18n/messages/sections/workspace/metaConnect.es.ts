/** `metaConnect.*` texts of "Continue with Facebook" for WhatsApp, Instagram and Messenger, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { metaConnectEn } from "./metaConnect.en";

export const metaConnectEs: Translation<typeof metaConnectEn> = {
  testMessage: "Enviar un mensaje de prueba",
  testHint: "Envía el mensaje desde tu WhatsApp y comprueba la respuesta en el mismo chat.",
  testMissingNumber: "Vuelve a conectar WhatsApp para obtener el número público de prueba.",
  continue: "Continuar con Facebook",
  intro: {
    whatsapp:
      "Inicia sesión con Facebook y luego elige o crea tu cuenta de WhatsApp Business y tu número en la ventana de Facebook. Nosotros nos encargamos de conectar el número.",
    instagram:
      "Inicia sesión con Facebook y elige la página a la que está vinculada tu cuenta profesional de Instagram. Nosotros nos encargamos de conectarla.",
    messenger: "Inicia sesión con Facebook y elige la página cuyos chats de Messenger responderá el asistente.",
  },
  orManual: "¿Ya tienes los ID y la clave? Puedes ingresarlos a mano.",
  preparing: "Preparando Facebook…",
  starting: "Iniciando…",
  openWindow: "Abrir la ventana de Facebook",
  openHint: "Tu navegador nos pidió esperar un clic: el inicio de sesión de Facebook se abre en una ventana nueva.",
  waiting: "Termina en la ventana de Facebook. Este cuadro espera mientras tanto.",
  finishing: "Conectando…",
  notices: {
    cancelled: "La ventana de Facebook se cerró antes de terminar. Inténtalo de nuevo cuando quieras.",
    failed: "Facebook no pudo completar el registro. Inténtalo de nuevo o ingresa los datos a mano.",
    unavailable:
      "El inicio de sesión de Facebook no se cargó (puede que lo bloquee un bloqueador de anuncios o de privacidad). Inténtalo más tarde o ingresa los datos a mano.",
  },
  pages: {
    title: "Elige una página",
    hint: "Las páginas que administras en Facebook.",
    instagramHint: "Solo una página vinculada a una cuenta profesional de Instagram puede conectar Instagram.",
    none: "Facebook no muestra páginas que administres. Empieza de nuevo y marca la página de tu negocio en la ventana de Facebook.",
    instagram: "Instagram: @{username}",
    instagramNoName: "Cuenta de Instagram vinculada",
    noInstagram: "Sin cuenta de Instagram vinculada",
    connect: "Conectar esta página",
    connecting: "Conectando…",
  },
  refusals: {
    meta_link_expired: "Este inicio de sesión con Facebook terminó. Empieza de nuevo.",
    meta_not_configured: "El inicio de sesión con Facebook no está disponible en este momento. Ingresa los datos a mano.",
    meta_permission_missing:
      "Facebook no dio todos los permisos que necesitamos. Empieza de nuevo y deja todas las casillas marcadas.",
    whatsapp_account_missing:
      "Facebook no devolvió ninguna cuenta de WhatsApp Business. Empieza de nuevo y elige o crea una.",
    whatsapp_number_missing: "Esa cuenta de WhatsApp Business todavía no tiene número de teléfono. Agrega uno en la ventana de Facebook.",
    whatsapp_pin_mismatch:
      "Este número tiene verificación en dos pasos con otro PIN. Desactívala en WhatsApp Manager y vuelve a intentarlo.",
    meta_page_not_found: "Facebook no dio acceso a esta página. Empieza de nuevo y márcala en la ventana de Facebook.",
    instagram_account_missing:
      "Esta página no tiene una cuenta profesional de Instagram vinculada. Vincula una en la configuración de Instagram o elige otra página.",
  },
  commentReplies: {
    title: "Respuestas a comentarios",
    toggle: "Responder por mensaje directo a comentarios con una palabra clave",
    description:
      "Cuando alguien escribe una de tus palabras clave en un comentario de una publicación, el asistente le envía un mensaje directo. Como máximo uno al día por persona y 60 por hora.",
    summaryOn: "Activadas, para: {keywords}",
    summaryOff: "Desactivadas",
    keywords: "Palabras clave",
    keywordsHint: "Una palabra o una frase corta; presiona Enter después de cada una. Hasta 20.",
    keywordInput: "Nueva palabra clave",
    addKeyword: "Agregar",
    removeKeyword: "Quitar “{keyword}”",
    replyText: "Mensaje directo",
    replyHint: "Hasta 1000 caracteres. El cliente puede responderlo y el asistente continúa la conversación.",
    save: "Guardar",
    saving: "Guardando…",
    savedToast: "Las respuestas a comentarios están guardadas",
    errors: {
      keywordsMissing: "Agrega al menos una palabra clave",
      replyMissing: "Escribe el mensaje",
      keyword: "Hasta 50 caracteres, en una sola línea",
      tooMany: "Hasta 20 palabras clave",
    },
  },
  tunnel: {
    title: "WhatsApp, Instagram y Messenger",
    text: "Conéctalos ahora con tu cuenta de Facebook, o más tarde en la página Canales.",
    connect: "Conectar {channel}",
    connected: "Conectado",
  },
};
