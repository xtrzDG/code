/** `assistantControls.*` texts of Settings → General's assistant controls card, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { assistantControlsEn } from "./assistantControls.en";

export const assistantControlsEs: Translation<typeof assistantControlsEn> = {
  title: "Controles del asistente",
  description: "Detén el asistente de inmediato si se equivoca: el cambio se aplica desde el siguiente mensaje.",
  handOver: {
    label: "Pasar a todos los clientes al equipo",
    hint: "Los mensajes nuevos esperan a tu equipo en la bandeja de entrada, y las llamadas van a tu número de desvío.",
  },
  actions: {
    title: "Lo que puede hacer el asistente",
    hint: "Una acción desactivada se rechaza; en su lugar, el asistente registra una solicitud o pasa al cliente a un compañero.",
    allOn: "Todas activadas",
    someOff: "Algunas desactivadas",
    create_booking: "Hacer reservas",
    reschedule_booking: "Mover reservas",
    cancel_booking: "Cancelar reservas",
    join_waitlist: "Agregar clientes a la lista de espera",
    create_lead: "Recibir solicitudes y pedidos",
    send_link: "Enviar enlaces",
    send_payment_link: "Enviar enlaces de pago de depósitos",
  },
  ownerOnly: "Solo un dueño puede cambiar esto.",
  handedOver: "Ahora todos los clientes van a tu equipo",
  resumed: "El asistente vuelve a responder por su cuenta",
  actionOff: "Acción desactivada",
  actionOn: "Acción activada",
};
