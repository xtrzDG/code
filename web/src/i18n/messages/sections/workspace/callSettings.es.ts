/** `callSettings.*` texts of Settings → Calls, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { callSettingsEn } from "./callSettings.en";

export const callSettingsEs: Translation<typeof callSettingsEn> = {
  description: "Qué pasa después de cada llamada: un resumen para tu personal y un mensaje a quienes llamaron sin que nadie los atendiera.",
  summaries: {
    title: "Resúmenes de llamadas",
    description:
      "Después de cada llamada, los chats del personal en Telegram y WhatsApp reciben quién llamó, qué quería, cómo terminó la llamada y todo lo que dijo el asistente que no está en tus datos. Las llamadas que nadie atendió se avisan en todos los canales, para que alguien devuelva la llamada.",
    toggle: "Enviar un resumen después de cada llamada",
    contactsHint: "Quién los recibe: los contactos del personal en Configuración → Notificaciones.",
    openContacts: "Contactos del personal",
    turnedOff: "Los resúmenes de llamadas están desactivados",
  },
  textBack: {
    title: "Mensaje tras una llamada perdida",
    description:
      "Cuando quien llama no logra hablar con nadie (la línea está ocupada, nadie contesta, cuelga pronto, el asistente no puede tomar la llamada o nadie atiende una transferencia), le escribimos en uno o dos minutos, en su idioma. Su respuesta sigue como conversación de WhatsApp en la bandeja de entrada.",
    toggle: "Escribir a quienes llamaron sin que nadie los atendiera",
    template: "Nombre de la plantilla de WhatsApp",
    templateHint: "El nombre de la plantilla de utilidad aprobada en tu número de WhatsApp: letras latinas minúsculas, dígitos y guiones bajos.",
    templateInvalid: "Usa solo letras latinas minúsculas, dígitos y guiones bajos.",
    marketingTemplate: "Meta clasifica esta plantilla como marketing. El mensaje tras una llamada perdida es un mensaje de servicio: indica una plantilla de utilidad sin promociones.",
    sms: "Enviar un SMS cuando WhatsApp no sea posible",
    smsHint: "Desde el remitente de SMS de la plataforma, cuando el número no tiene WhatsApp o la plantilla es rechazada.",
    smsNeedsTextBack: "Primero activa los mensajes a quienes llamaron sin que nadie los atendiera.",
    rules: "Cada persona que llama recibe como máximo un mensaje al día. No escribimos a los clientes que pidieron no recibir mensajes ni a los que ya te están escribiendo.",
    turnedOff: "Los mensajes a quienes llamaron sin que nadie los atendiera están desactivados",
    smsTurnedOff: "Los SMS a quienes llamaron sin que nadie los atendiera están desactivados",
    readiness: {
      whatsapp: "Quienes llaman reciben tu plantilla de WhatsApp.",
      sms: "Quienes llaman reciben un SMS.",
      none: "Todavía no se puede enviar nada: conecta WhatsApp e indica el nombre de la plantilla, o permite los SMS.",
      noneWithoutSms: "Todavía no se puede enviar nada: conecta WhatsApp e indica el nombre de la plantilla aprobada.",
      off: "Los mensajes tras llamadas perdidas están desactivados.",
    },
    whatsappMissing: "WhatsApp no está conectado.",
    connectWhatsapp: "Conectar WhatsApp",
    smsMissing: "Los SMS no están disponibles en este momento. Contacta al soporte.",
    smsNoSender:
      "No se pueden enviar SMS mientras el número de SMS de la plataforma espera la aprobación de los operadores telefónicos. Hasta entonces, solo escribimos por WhatsApp a quienes llamaron.",
    smsNeedsRegistration:
      "Los SMS a quienes te llaman no están disponibles: en tu país, los operadores solo aceptan mensajes de empresas desde un remitente registrado a nombre de tu negocio, algo que todavía no ofrecemos. Escribimos por WhatsApp a quienes llamaron.",
  },
  recording: {
    title: "Grabación de llamadas",
    description:
      "Desactivada salvo que la actives. Cuando está activada, el audio de cada llamada se guarda para escucharlo en la ficha de la llamada, durante el tiempo que indique Configuración → Privacidad. Cuando está desactivada, el audio se elimina justo después de la llamada y la transcripción se guarda sin números de teléfono, de tarjeta ni de cuenta, ni direcciones de correo electrónico.",
    toggle: "Grabar llamadas",
    noticeTitle: "Lo que oye quien llama al inicio de cada llamada",
    noticeGreeting: "Hola, le atiende el asistente de IA de {business}.",
    noticeRecorded: "La llamada se graba. Si no desea que se grabe, solo dígalo y seguiremos sin grabar.",
    noticeOperator: "¿Prefiere hablar con una persona? Solo diga “operador”.",
    noticePrivacy: "{business} es responsable de sus datos y solo los usa para atender su solicitud. Para el aviso de privacidad completo, pídame el enlace o consulte nuestra página web.",
    noticeHint: "En cada idioma de tu negocio. Quien llama puede rechazar la grabación y la llamada sigue sin grabarse; quién es responsable de sus datos, para qué se usan y dónde leer el aviso de privacidad completo se dicen tanto si grabas como si no.",
    turnedOff: "La grabación de llamadas está desactivada",
    stateOn: "Activada",
    stateOff: "Desactivada",
  },
  transfers: {
    title: "Transferencias al personal",
    description:
      "Solo para casos poco frecuentes, durante tu horario de atención: una queja, un asunto urgente que debe atender tu personal o alguien que sigue insistiendo en hablar con una persona después de que el asistente intentó ayudar. Cualquier otro pedido de hablar con una persona se convierte en una solicitud de devolución de llamada en la bandeja de entrada. Después de la transferencia, la plataforma de voz puede seguir tratando la llamada, así que informa antes al personal que atiende estas llamadas. De la parte de la llamada con el personal no guardamos nada: ni transcripción, ni resumen, ni grabación.",
    descriptionItaly:
      "Solo para casos poco frecuentes, durante tu horario de atención: una queja, un asunto urgente que debe atender tu personal o alguien que sigue insistiendo en hablar con una persona después de que el asistente intentó ayudar. Cualquier otro pedido de hablar con una persona se convierte en una solicitud de devolución de llamada en la bandeja de entrada. Después de la transferencia, la plataforma de voz puede seguir tratando la llamada, así que la legislación laboral italiana (art. 4 del Estatuto de los Trabajadores) exige que el personal que atiende estas llamadas sea informado de antemano. De la parte de la llamada con el personal no guardamos nada: ni transcripción, ni resumen, ni grabación.",
    confirm: "Transferir llamadas al personal en casos poco frecuentes",
    confirmHint: "Desactivado de forma predeterminada. Al activarlo confirmas que se informó al personal que atiende las llamadas transferidas.",
    confirmedOn: "Activado el {date}",
    number: "Número del personal para transferencias",
    numberHint: "Cualquier país y formato. Si lo dejas vacío, las llamadas van al celular de un encargado de Configuración → Notificaciones.",
    goesTo: "Las llamadas van a",
    numberRule: "Solo un celular o un fijo de tu país o de un país de la UE, nunca un número de tarificación adicional, de costo compartido o satelital.",
    numberRuleEu: "Solo un celular o un fijo de tu país o de otro país de la UE, nunca un número de tarificación adicional, de costo compartido o satelital.",
    openContacts: "Números del personal",
    noticeTemplate: "Modelo de aviso para tu personal",
    turnedOff: "Las transferencias al personal están desactivadas",
    readiness: {
      ready: "En casos poco frecuentes, quien llama se transfiere a tu personal durante el horario de atención.",
      off: "Transferencias desactivadas: quien necesita a una persona deja una solicitud de devolución de llamada en la bandeja de entrada.",
      noNumber: "No hay ningún número del personal al que transferir las llamadas: agrega uno arriba.",
    },
  },
  template: {
    title: "Texto de la plantilla",
    description:
      "Crea en Meta Business Manager una plantilla de utilidad de WhatsApp con este texto, con una traducción por idioma; su único parámetro es el nombre de tu negocio. Quien llama la recibe en su idioma, o en inglés si no hay traducción.",
    body: "Texto para la plantilla",
    languages: {
      one: "{count} idioma",
      other: "{count} idiomas",
    },
  },
  history: {
    title: "Últimos mensajes tras llamadas perdidas",
    description: "Las últimas 20 personas que llamaron sin que nadie las atendiera, y lo que se les envió.",
    empty: "Todavía no hay llamadas perdidas",
    emptyDescription: "Aquí aparecerán quienes llamen sin que nadie los atienda.",
    hiddenNumber: "Número oculto",
    openConversation: "Abrir conversación",
    notSentBecause: "No enviado: {reason}",
    statuses: {
      queued: "Enviando",
      sent: "Enviado",
      failed: "No entregado",
      skipped: "No enviado",
    },
    channels: {
      whatsapp: "WhatsApp",
      sms: "SMS",
    },
    reasons: {
      no_answer: "Sin respuesta",
      busy: "Línea ocupada",
      abandoned: "Colgó antes de que contestaran",
      line_failed: "Llamada no conectada",
      not_started: "El asistente no pudo tomar la llamada",
      no_speech: "Colgó sin hablar",
      transfer_unanswered: "Transferencia sin respuesta",
      callback_requested: "Pidió que le devolvieran la llamada",
    },
    skipReasons: {
      turned_off: "los mensajes tras llamadas perdidas estaban desactivados",
      opted_out: "el cliente pidió no recibir mensajes",
      already_texted: "ya recibió un mensaje hoy",
      daily_limit: "se alcanzó el límite diario",
      in_conversation: "ya te está escribiendo",
      no_channel: "no hay canal desde el que enviar",
      not_live: "el asistente no estaba en vivo",
      no_caller_number: "el número estaba oculto",
      too_late: "la llamada se informó demasiado tarde",
    },
  },
};
