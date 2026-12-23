/** `channelPages.*` texts of the Channels pages on a phone, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { channelPagesEn } from "./channelPages.en";

export const channelPagesEs: Translation<typeof channelPagesEn> = {
  heading: "Configurar",
  back: "Todos los canales",
  website: {
    title: "Chat del sitio web",
    hint: "Color, botón, el código para tu sitio y dónde puede aparecer",
  },
  calls: {
    title: "Desvío de llamadas",
    hint: "Códigos que envían al asistente las llamadas que no contestas",
  },
  share: {
    title: "Compartir",
    hint: "Enlaces, un código QR y una tarjeta para la mesa",
  },
  off: {
    website: "El chat del sitio web está desactivado. Actívalo en los canales para elegir su aspecto y ponerlo en tu sitio.",
    calls: "El canal de teléfono no está conectado. Conéctalo en los canales para obtener tus códigos de desvío.",
  },
};
