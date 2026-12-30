/** `messageDelivery.*` in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { messageDeliveryEn } from "./messageDelivery.en";

export const messageDeliveryEs: Translation<typeof messageDeliveryEn> = {
  label: "Entrega",
  states: {
    sending: "Enviando…",
    retrying: "Aún no entregado, reintentando",
    delivered: "Entregado",
    failed: "No entregado",
  },
  nextAttempt: "próximo intento a las {time}",
  reasons: {
    rate_limited: "la app de mensajería pidió esperar",
    provider_unavailable: "la app de mensajería no respondió",
    recipient_refused: "la app de mensajería lo rechazó (puede que el cliente haya bloqueado al negocio o que se cerrara la ventana de 24 horas)",
    template_rejected: "WhatsApp no aceptó la plantilla de mensaje",
    channel_disconnected: "el canal ya no está conectado",
    credential_rejected: "el acceso al canal dejó de funcionar: vuelve a conectarlo en Canales",
    not_configured: "ningún canal puede entregar este mensaje",
    expired: "su momento pasó antes de que pudiera enviarse",
  },
};
