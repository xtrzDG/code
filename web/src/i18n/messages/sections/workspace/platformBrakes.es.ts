/** `platformBrakes.*` texts of the admin System page's platform brakes, payment reconciliation and campaign hold cards, in Spanish. */

import type { Translation } from "../../../translate";
import type { platformBrakesEn } from "./platformBrakes.en";

export const platformBrakesEs: Translation<typeof platformBrakesEn> = {
  brakes: {
    title: "Frenos de la plataforma",
    description:
      "La pausa detiene todos los asistentes a la vez: los clientes leen, en su idioma, que un compañero se encarga, y las llamadas van al teléfono del personal del negocio. El freno por presupuesto diario hace lo mismo hasta la medianoche UTC.",
    states: {
      running: "Los asistentes responden",
      paused: "Todos los asistentes están en pausa",
      stopped: "Freno por presupuesto diario activo",
    },
    pausedSince: "En pausa desde {time}",
    reason: "Motivo:",
    budget:
      "Hoy se gastó el {percent}% del presupuesto diario; los asistentes se detienen al {stop}%.",
    noBudget:
      "No hay presupuesto diario configurado: nada detiene a los asistentes.",
    pause: "Pausar todos los asistentes",
    resume: "Reanudar todos los asistentes",
    pauseTitle: "¿Pausar todos los asistentes?",
    pauseDescription:
      "El asistente de cada negocio deja de responder de inmediato. Los clientes pasan al equipo y las llamadas al teléfono del personal hasta que reanudes. El registro de auditoría guarda tu motivo.",
    resumeTitle: "¿Reanudar todos los asistentes?",
    resumeDescription:
      "El asistente de cada negocio vuelve a responder de inmediato. El registro de auditoría guarda tu motivo.",
    paused: "Todos los asistentes están en pausa",
    resumed: "Los asistentes vuelven a responder",
  },
  reconciliation: {
    title: "Conciliación de pagos",
    description:
      "Una vez al día, los pagos de la última semana se comparan con Flitt y Stripe. Una diferencia nunca se corrige automáticamente: revísala en el proveedor.",
    notYet: "Todavía no se hizo ninguna conciliación hoy ni ayer.",
    summary:
      "Hecha {time}: {checked} pagos comparados, {unreadable} no se pudieron leer.",
    allMatch: "Todos los pagos coinciden con el proveedor",
    differs: "Se encontraron diferencias",
    client: "Cliente",
    provider: "Proveedor",
    recorded: "Aquí",
    atProvider: "En el proveedor",
    kind: "Diferencia",
    providers: {
      flitt: "Flitt",
      stripe: "Stripe",
    },
    statuses: {
      created: "Creado",
      processing: "Procesando",
      approved: "Pagado",
      declined: "Rechazado",
      expired: "Vencido",
      reversed: "Reembolsado",
    },
    kinds: {
      paid_at_provider: "Pagado en el proveedor, sin pagar aquí",
      failed_at_provider: "Fallido en el proveedor, pagado aquí",
      reversed_at_provider: "Reembolsado en el proveedor, pagado aquí",
      renewal_paid_at_provider:
        "Renovación pagada en el proveedor, sin registrar aquí",
    },
  },
  campaignHolds: {
    title: "Campañas retenidas para revisión",
    description:
      "La campaña de visitas de regreso de un cliente deja de escribir cuando el 5% o más de al menos 40 clientes a los que escribió en 30 días pidió no recibir más mensajes. Acuerda con el dueño un público más reducido antes de levantar la retención; después solo cuentan los mensajes enviados desde entonces.",
    client: "Cliente",
    heldSince: "Retenida desde",
    optedOut: "Se dieron de baja",
    optedOutOf: "{optedOut} de {sent}",
    release: "Levantar la retención",
    releaseTitle: "¿Levantar la retención de esta campaña?",
    releaseDescription:
      "La campaña vuelve a escribir a los clientes del negocio desde su próxima ejecución horaria, y se avisa a los dueños. El registro de auditoría del cliente guarda tu motivo.",
    released: "La campaña vuelve a escribir",
  },
};
