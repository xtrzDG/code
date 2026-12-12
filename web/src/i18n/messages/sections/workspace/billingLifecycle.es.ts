/** `billingLifecycle.*` texts of Settings → Billing (why owners cancel, the offers instead, the seasonal pause), in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { billingLifecycleEn } from "./billingLifecycle.en";

export const billingLifecycleEs: Translation<typeof billingLifecycleEn> = {
  reasons: {
    too_expensive: "Cuesta demasiado",
    seasonal_break: "Cerramos por temporada",
    not_enough_use: "Ahora nos escriben o llaman muy pocos clientes",
    missing_feature: "No hace algo que necesitamos",
    answer_quality: "Las respuestas no son lo bastante buenas",
    switched_provider: "Nos cambiamos a otro servicio",
    closing_business: "Vamos a cerrar el negocio",
    somethingElse: "Otro motivo",
  },
  cancel: {
    reasonLegend: "¿Cuál es el motivo principal?",
    reasonHint: "Nos ayuda a mejorar, y quizá haya algo que te convenga más que cancelar.",
    detailsLabel: "¿Quieres agregar algo?",
    detailsPlaceholder: "Con tus propias palabras",
    continue: "Continuar",
    offerTitle: "Antes de irte",
    cancelAnyway: "No, cancelar de todos modos",
    back: "Volver",
  },
  offerKinds: {
    pause: "Pausa de temporada",
    downgrade: "Plan más económico",
    credit: "Crédito único",
  },
  offers: {
    pause: {
      title: "Mejor toma una pausa de temporada",
      description:
        "Un mes en pausa cuesta {price}: el asistente sigue recibiendo solicitudes, tus canales siguen conectados y el servicio completo vuelve solo.",
      confirm: { one: "Pausar {count} mes", other: "Pausar {count} meses" },
    },
    downgrade: {
      title: "Conserva tu asistente por menos",
      description:
        "“{plan}” cuesta {price}. Tus respuestas, canales y configuración siguen igual; el nuevo precio se aplica desde la próxima factura.",
      confirm: "Cambiar a “{plan}”",
    },
    credit: {
      title: "Quédate y te regalamos {amount}",
      description: "Abonamos {amount} a tu cuenta; se descuenta de tu próxima factura.",
      confirm: "Aceptar el crédito",
    },
    taken: {
      pause: "La pausa está programada",
      downgrade: "El plan cambió",
      credit: "El crédito ya está en tu cuenta",
    },
  },
  pause: {
    title: "Pausa de temporada",
    description:
      "¿Cierras por temporada? Pausa en lugar de cancelar: el asistente sigue recibiendo solicitudes, tus canales siguen conectados y el servicio completo vuelve solo.",
    price: "{price} al mes, el {percent}% de tu plan",
    monthsLegend: "Cuánto tiempo",
    months: { one: "{count} mes", other: "{count} meses" },
    window: "Del {start} al {until}",
    submit: "Pausar desde el {date}",
    allowance: "Pausa usada: {months} en {window}.",
    allowanceMonths: { one: "{used} de {cap} mes", other: "{used} de {cap} meses" },
    allowanceWindow: { one: "el último mes", other: "los últimos {window} meses" },
    scheduledTitle: "Pausa programada",
    scheduled:
      "Del {start} al {until} el asistente solo recibe solicitudes. Los pagos automáticos están suspendidos; los pagos a precio completo se reanudan después de la pausa.",
    callOff: "Anular la pausa",
    calledOff: "La pausa está anulada",
    pausedTitle: "En pausa hasta el {date}",
    paused:
      "El asistente solo recibe solicitudes; tus canales siguen conectados. Cada mes en pausa se factura al {percent}% de tu plan.",
    resume: "Reanudar el servicio completo",
    resumeTitle: "¿Reanudar ahora el servicio completo?",
    resumeDescription:
      "El asistente vuelve a responder a los clientes y a tomar reservas. Si este mes de pausa ya está pagado, el servicio completo vuelve cuando termine; si no, ahora mismo, y el siguiente periodo debe pagarse.",
    resumed: "El servicio completo está volviendo",
    plansHint: "Durante la pausa el plan sigue igual; reanuda el servicio completo para cambiarlo.",
    unavailable: {
      not_active: "La pausa es posible con una suscripción mensual pagada.",
      not_monthly: "Un plan anual no se puede pausar.",
      allowance_used: "Ya usaste cuatro meses de pausa en los últimos doce; podrás volver a pausar más adelante.",
    },
  },
  facts: {
    pause: "Pausa de temporada",
  },
  errors: {
    offerGone: "Esta oferta ya no está disponible. Cierra la ventana e inténtalo de nuevo.",
    pauseGone: "Ahora no es posible pausar. Recarga la página para ver por qué.",
  },
};
