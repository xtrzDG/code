/** `handoffs.*` in Spanish: conversations that need a person (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { handoffsEn } from "./handoffs.en";

export const handoffsEs: Translation<typeof handoffsEn> = {
  urgency: {
    critical: "Crítica",
    high: "Urgente",
    normal: "Media",
    low: "Baja",
  },
  reason: {
    customer_request: "Pidió hablar con una persona",
    complaint: "Queja",
    vip_guest: "Cliente VIP",
    non_standard_request: "Solicitud fuera de lo común",
    unknown_answer: "El asistente no sabía la respuesta",
    emergency: "Emergencia",
    sensitive_topic: "Tema delicado",
    profile_rule: "Una de tus reglas",
    unverified_numbers: "Precios o cifras sin confirmar",
  },
  status: {
    pending: "Avisando al personal",
    notified: "Personal avisado",
    notification_failed: "El aviso falló",
    resolved: "Resuelta",
  },
  notificationFailedHint: "El personal no recibió el aviso. Devuélvele la llamada al cliente y revisa los contactos en la configuración.",
  summaryCodes: {
    model_declined: "El asistente no quiso responder a este mensaje.",
    model_unavailable: "El asistente no estuvo disponible por un momento y no pudo responder.",
    answer_unfinished: "El asistente no pudo terminar su respuesta.",
    unverified_values: "El asistente retuvo una respuesta con cifras o afirmaciones que no están en los datos de tu negocio.",
    call_booking_unverified_values:
      "En la llamada, el asistente mencionó cifras que no están en los datos de tu negocio. Compara la reserva de esta llamada con la transcripción.",
    call_request_unverified_values:
      "En la llamada, el asistente mencionó cifras que no están en los datos de tu negocio. Compara la solicitud de esta llamada con la transcripción.",
    reply_undelivered: "La respuesta del asistente no le llegó al cliente. Contáctalo de otra forma.",
    data_erased: "Datos borrados a petición del cliente.",
  },
  summaryCodesWithValues: {
    unverified_values:
      "El asistente retuvo una respuesta con cifras o afirmaciones que no están en los datos de tu negocio ({values}).",
    call_booking_unverified_values:
      "En la llamada, el asistente mencionó cifras que no están en los datos de tu negocio ({values}). Compara la reserva de esta llamada con la transcripción.",
    call_request_unverified_values:
      "En la llamada, el asistente mencionó cifras que no están en los datos de tu negocio ({values}). Compara la solicitud de esta llamada con la transcripción.",
  },
  quote: {
    customer: "El mensaje del cliente",
    reply: "La respuesta que no llegó",
  },
};
