/** `adminActions.*` texts of the admin client page's account actions, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminActionsEn } from "./adminActions.en";

export const adminActionsEs: Translation<typeof adminActionsEn> = {
  menu: "Acciones de la cuenta",
  reasonLabel: "Motivo",
  reasonHint: "Queda en el registro de auditoría del cliente, con tu nombre.",
  reasonShort: "Indica el motivo en al menos 8 caracteres.",
  done: "Guardado en la cuenta del cliente",
  autoDebitNote:
    "Este cliente paga automáticamente: a la tarjeta se le sigue cobrando el importe acordado en el pago. Los descuentos y el crédito se aplican a las facturas pagadas en el panel o por transferencia bancaria.",
  extend: {
    action: "Extender la prueba",
    title: "Extender la prueba de {name}",
    description:
      "Una prueba en curso termina más tarde; una prueba que terminó sin pago vuelve a empezar hoy, sus facturas se anulan y el servicio completo vuelve.",
    days: "Días extra",
    daysHint: "De 1 a 60 días.",
    daysInvalid: "Ingresa un número entero de días de 1 a 60.",
    confirm: "Extender",
  },
  discount: {
    action: "Dar un descuento",
    title: "Un descuento para {name}",
    description:
      "Los periodos que empiezan hasta el último día, inclusive, se facturan con este descuento sobre el precio, antes de impuestos. Un descuento nuevo reemplaza al actual.",
    percent: "Descuento, %",
    percentInvalid: "Ingresa un porcentaje entero de 1 a 100.",
    lastDay: "Último día",
    lastDayHint: "En la zona horaria del cliente; como máximo, dentro de tres años.",
    lastDayInvalid: "Elige un día a partir de hoy.",
    confirm: "Dar el descuento",
  },
  credit: {
    action: "Otorgar crédito",
    title: "Crédito para {name}",
    description:
      "El crédito se descuenta del precio de las próximas facturas, antes de impuestos, hasta agotarse. Una factura anulada devuelve su crédito.",
    amount: "Importe, {currency}",
    amountInvalid: "Ingresa un importe mayor que cero (como máximo dos decimales).",
    confirm: "Otorgar crédito",
  },
  waive: {
    action: "Condonar la tarifa de configuración",
    title: "¿Condonar la tarifa de configuración de {name}?",
    description:
      "La factura impaga de la tarifa de configuración se anula y esa tarifa no se vuelve a facturar. Una tarifa ya pagada se reembolsa a través del proveedor de pagos, no aquí.",
    confirm: "Condonar la tarifa",
  },
  payment: {
    action: "Registrar un pago",
    title: "Registrar un pago de {name}",
    description:
      "El dinero que llegó fuera del pago con tarjeta salda ahora una factura abierta. Un periodo pagado devuelve el servicio completo, como lo haría un pago con tarjeta.",
    invoice: "Factura",
    noOpenInvoices: "El cliente no tiene facturas abiertas.",
    method: "Cómo llegó",
    methods: {
      bank_transfer: "Transferencia bancaria",
      cash: "Efectivo",
    },
    reference: "Referencia",
    referenceHint: "La referencia del extracto bancario o el número del recibo de efectivo.",
    referenceInvalid: "Ingresa la referencia (hasta 120 caracteres).",
    confirm: "Marcar como pagada",
  },
  plan: {
    action: "Cambiar el plan",
    title: "Cambiar el plan de {name}",
    description:
      "La próxima factura usa el precio de la lista de precios, sin pasar por el pago. Si cambia lo que se cobra, los pagos automáticos se detienen y las facturas impagas al precio anterior se anulan; un plan sin voz desactiva el agente de voz.",
    plan: "Nuevo plan",
    period: "Facturación",
    confirm: "Cambiar el plan",
  },
  account: {
    title: "Otorgado al cliente",
    description: "Lo que el equipo de la plataforma le dio a esta cuenta: la prueba, un descuento, crédito y la tarifa de configuración.",
    trialEnds: "Fin de la prueba",
    noTrial: "No hay prueba en curso",
    discount: "Descuento",
    discountActive: "{percent} en los periodos que empiezan hasta el {date}",
    discountEnded: "{percent}, terminó el {date}",
    noDiscount: "Ninguno",
    credit: "Crédito restante",
    setupFee: "Tarifa de configuración",
    setupFeeWaived: "Condonada",
    setupFeeCharged: "Se cobra cuando corresponde",
    noSubscription: "El cliente todavía no tiene suscripción: las acciones de la cuenta necesitan una.",
  },
  onboarding: {
    title: "Configuración llave en mano solicitada",
    description: "El {date} el dueño pidió al equipo de la plataforma que configurara el negocio ({plan}).",
    markDone: "Marcar como hecha",
    marked: "La configuración llave en mano está marcada como hecha",
  },
};
