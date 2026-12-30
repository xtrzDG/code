/** `billingCard.*` texts of Settings → Billing (the card on file, payment retries, the trial's "Save card" prompt), in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { billingCardEn } from "./billingCard.en";

export const billingCardEs: Translation<typeof billingCardEn> = {
  title: "Tarjeta para pagos",
  description: "Los pagos automáticos de la suscripción se cobran a esta tarjeta.",
  endingIn: "Tarjeta terminada en {digits}",
  expires: "Vence el {date}",
  noExpiry: "Vencimiento no informado",
  expiryStates: {
    expired: "Vencida",
    expiring: "Vence pronto",
  },
  facts: {
    provider: "Servicio de pago",
    savedAt: "Guardada el",
  },
  noCard: "Todavía no hay una tarjeta guardada",
  noCardTrial: "Guarda una tarjeta y la suscripción seguirá sola cuando termine la prueba.",
  noCardPaid: "Guarda una tarjeta para que los próximos pagos se hagan solos.",
  cardWithoutDetails: "Hay una tarjeta guardada en {provider}. Sus datos aparecerán aquí después del próximo pago.",
  expiredHint: "Esta tarjeta venció. Usa una tarjeta nueva para el próximo pago.",
  expiringHint: "Esta tarjeta vence pronto. Usa una tarjeta nueva para que el próximo pago se complete.",
  noCharge: "Guardar una tarjeta no cobra nada: el servicio de pago solo la verifica.",
  payToSave: "Al pagar la factura pendiente se guarda la tarjeta con la que pagas.",
  setupFeeNow: "Al guardar la tarjeta se cobra ahora la tarifa única de configuración de {amount}. Los pagos mensuales empiezan cuando termine la prueba.",
  retryUsesNewCard: "El próximo intento se cobrará a la tarjeta que guardes.",
  save: "Guardar tarjeta",
  update: "Actualizar tarjeta",
  opening: "Abriendo…",
  retry: {
    title: "El pago automático no se completó",
    declined: "La tarjeta fue rechazada. Volveremos a intentarlo automáticamente.",
    outcomes: {
      claimed: "El intento {attempt} de {total} está en curso.",
      approved: "El intento {attempt} de {total} se completó. El pago se está confirmando.",
      declined: "El intento {attempt} de {total} fue rechazado.",
      processing: "El intento {attempt} de {total} se está procesando.",
      failed: "El intento {attempt} de {total} no llegó al servicio de pago.",
      not_possible: "El intento {attempt} de {total} no fue posible: no hay una tarjeta guardada a la que cobrar.",
      skipped: "El intento {attempt} de {total} se omitió.",
    },
    next: "Próximo intento: {date}",
    noMore: "No hay más intentos. Desde el {date}, el asistente solo recibe solicitudes.",
  },
  trialPrompt: {
    title: { one: "Queda {count} día de prueba", other: "Quedan {count} días de prueba" },
    body: "No se cobra nada hasta el {date}: guarda una tarjeta ahora y el asistente seguirá respondiendo después de la prueba.",
    bodyWithSetupFee: "Guarda una tarjeta ahora: con ella se paga la tarifa única de configuración de {amount}, y desde el {date} se le cobran los pagos mensuales. El asistente seguirá respondiendo después de la prueba.",
  },
  returned: {
    title: "Guardando tu tarjeta",
    pending: "La tarjeta aparecerá aquí cuando el servicio de pago la confirme, normalmente en menos de un minuto.",
    savedTitle: "Tarjeta guardada",
    saved: "Los pagos automáticos ahora se cobran a esta tarjeta.",
  },
  errors: {
    cannotSave: "Ahora no se puede guardar una tarjeta. Paga la factura pendiente: así se guarda la tarjeta con la que pagas.",
  },
};
