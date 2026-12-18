/** `conversationMedia.*` in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { conversationMediaEn } from "./conversationMedia.en";

export const conversationMediaEs: Translation<typeof conversationMediaEn> = {
  label: "Archivos adjuntos",
  kinds: {
    audio: "Mensaje de voz",
    image: "Foto",
    location: "Ubicación",
    contact: "Tarjeta de contacto",
    sticker: "Sticker",
    file: "Archivo",
  },
  voice: {
    transcript: "Transcripción",
    play: "Reproducir",
    playLabel: "Reproducir el mensaje de voz",
    playerLabel: "Mensaje de voz del cliente",
    playerUnsupported: "Tu navegador no puede reproducir audio aquí.",
    loading: "Cargando…",
    missing: "Este mensaje de voz ya no está disponible: se eliminó al terminar el plazo de conservación o junto con los datos del cliente.",
    error: "No se pudo cargar el mensaje de voz. Vuelve a intentarlo en un minuto.",
    retry: "Reintentar",
  },
  photo: {
    alt: "Foto enviada por el cliente",
    altWithCaption: "Foto enviada por el cliente: {caption}",
    open: "Abrir la foto",
    viewerTitle: "Foto del cliente",
    unavailable: "No se pudo mostrar la foto: se eliminó o tu sesión terminó.",
  },
  place: {
    openMap: "Abrir en mapas",
    openMapLabel: "Abrir en mapas: {place} (se abre en una pestaña nueva)",
    unnamed: "Ubicación compartida",
  },
  deleted: "El archivo se eliminó al terminar el plazo de conservación.",
  problems: {
    unsupported_kind: "El asistente no puede leer esto y le pidió al cliente que lo escriba.",
    too_large: "Demasiado grande para abrirlo: se le pidió al cliente que lo escriba.",
    too_long: "Demasiado largo para transcribirlo: se le pidió al cliente que lo escriba.",
    unavailable: "La app de mensajería ya no tenía este archivo: se le pidió al cliente que lo escriba.",
    unrecognized_format: "Es un formato que el asistente no lee: se le pidió al cliente que lo escriba.",
    not_understood: "No se distinguieron las palabras: se le pidió al cliente que lo escriba.",
  },
};
