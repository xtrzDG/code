/** `digestChannels.*` in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { digestChannelsEn } from "./digestChannels.en";

export const digestChannelsEs: Translation<typeof digestChannelsEn> = {
  title: "Dónde llegan",
  email: "Correo electrónico",
  emailTo: "A {email}",
  emailMissing: "Inicias sesión con tu teléfono, así que no hay un correo electrónico al que enviarlos.",
  emailNotReady: "El correo electrónico no está disponible en este momento.",
  push: "Dispositivos",
  devices: { one: "{count} dispositivo tiene las notificaciones activadas", other: "{count} dispositivos tienen las notificaciones activadas" },
  noDevices: "Todavía ningún dispositivo tiene las notificaciones activadas.",
  manageDevices: "Configuración de notificaciones",
  telegram: "Telegram",
  telegramHint: "El informe completo, desde la cuenta de Telegram de la plataforma.",
  telegramChat: "Chat de Telegram",
  telegramNoChats: "Primero vincula un chat de Telegram: Canales → Notificaciones al personal en Telegram.",
  openChannels: "Abrir Canales",
  telegramNotReady: "Telegram no está disponible en este momento.",
  whatsapp: "WhatsApp",
  whatsappHint: "Un breve resumen con un enlace, desde el número de la plataforma.",
  whatsappNumber: "Tu número de WhatsApp",
  whatsappNumberHint: "Con el código de país. Al elegir WhatsApp aceptas recibir estos mensajes.",
  whatsappNotReady: "Los resúmenes por WhatsApp no están disponibles en este momento.",
  save: "Guardar",
  invalidNumber: "Introduce el número completo, empezando por + y el prefijo internacional.",
  refusals: {
    telegramNotAvailable: "Los resúmenes por Telegram no están disponibles en este momento.",
    telegramChatNotLinked: "Ese chat ya no está vinculado a este negocio. Elige otro o vuelve a vincularlo.",
    whatsappNotAvailable: "Los resúmenes por WhatsApp no están disponibles en este momento.",
    whatsappNumberMissing: "Ingresa el número de WhatsApp al que se envían los resúmenes.",
  },
};
