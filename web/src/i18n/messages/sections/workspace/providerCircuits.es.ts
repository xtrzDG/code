/** `providerCircuits.*` texts of the admin System page's provider circuits card, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { providerCircuitsEn } from "./providerCircuits.en";

export const providerCircuitsEs: Translation<typeof providerCircuitsEn> = {
  title: "Disyuntores de proveedores",
  description:
    "Cada proveedor por el que envían los procesos en segundo plano tiene un disyuntor. Cinco fallos en un minuto lo abren: los mensajes esperan sin ninguna llamada, y un intento de prueba sale 30 s después. Cada proveedor ocupa como máximo la mitad de los hilos de entrega de un proceso.",
  none: "Ningún proceso informó de sus disyuntores",
  noneDescription: "Los procesos informan de sus disyuntores en cada latido; un proceso de una versión anterior no informa de ninguno.",
  circuit: "Disyuntor",
  state: "Estado",
  workers: "Procesos sin cerrar",
  workersOf: "{notClosed} de {total}",
  failures: "Fallos, último minuto",
  opened: "Apertura",
  states: {
    closed: "Cerrado",
    half_open: "Reintentando",
    open: "Abierto",
  },
  providers: {
    meta: "Meta (WhatsApp, Messenger, Instagram)",
    telegram: "Cuentas automáticas de Telegram",
    platform_bot: "Cuenta automática de la plataforma",
    twilio_sms: "Mensajes SMS (Twilio)",
    smtp: "Correo electrónico (SMTP)",
    flitt: "Pagos (Flitt)",
    stripe: "Pagos (Stripe)",
    elevenlabs: "Voz (ElevenLabs)",
    web_push: "Notificaciones push web",
    google_calendar: "Google Calendar",
    cal_com: "Sistema de reservas (Cal.com)",
    twilio_numbers: "Números de teléfono (Twilio)",
  },
};
