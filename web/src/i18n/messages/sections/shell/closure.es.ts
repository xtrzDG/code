/** `closure.*` texts of closing and deleting a business or an account, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { closureEn } from "./closure.en";

export const closureEs: Translation<typeof closureEn> = {
  banner: {
    label: "Cierre del negocio",
    title: "Este negocio se está cerrando",
    countdown: {
      one: "Todo su contenido se eliminará para siempre en {count} día, el {date}",
      other: "Todo su contenido se eliminará para siempre en {count} días, el {date}",
    },
    due: "Pasaron los 30 días: la eliminación empieza dentro de una hora.",
    deleting: "El negocio se está eliminando. Ya no se puede detener.",
    unpaid: "Se cerró porque la suscripción terminó sin pago.",
    keep: "Conservar el negocio",
    pay: "Pagar para conservarlo",
    open: "Detalles del cierre",
    kept: "El negocio vuelve a estar abierto",
  },
  zone: {
    title: "Cerrar este negocio",
    description:
      "Para cuando el negocio deja de usar el asistente. Un dueño puede cambiar de opinión durante 30 días; después, el negocio se elimina para siempre.",
    willPause: "El asistente deja de responder a los clientes, y todos los canales se desconectan.",
    willStopCharges: "Los cobros automáticos se detienen: no se factura nada más.",
    willDelete:
      "Después de 30 días, todo lo del negocio se elimina para siempre: conversaciones, clientes, reservas, grabaciones, archivos y conocimiento.",
    willKeep: "Las facturas emitidas y el registro de actividad se conservan durante el tiempo que exige la ley.",
    exportFirst: "Primero descarga una copia completa de los datos",
    action: "Cerrar el negocio…",
    dialogTitle: "¿Cerrar el negocio?",
    dialogDescription:
      "El asistente deja de responder y los canales se desconectan ahora. El negocio se elimina para siempre en 30 días, salvo que un dueño decida conservarlo.",
    confirm: "Cerrar el negocio",
    closing: "Cerrando…",
    closed: "El negocio se está cerrando",
    pendingTitle: "El negocio se está cerrando",
    closedBy: "{name} lo cerró el {date}",
    closedOn: "Cerrado el {date}",
    unpaidHint: "Se cerró porque la suscripción terminó sin pago: paga en Facturación y luego conserva el negocio aquí.",
    keepHint: "Al conservarlo, los canales vuelven; activa de nuevo el asistente cuando estés listo.",
    keep: "Conservar el negocio",
    billing: "Abrir Facturación",
    export: "Descargar los datos",
    deletingTitle: "El negocio se está eliminando",
    deletingDescription:
      "La eliminación empezó y ya no se puede detener. Los dueños reciben el certificado de eliminación en Cuenta → Seguridad.",
  },
  account: {
    title: "Eliminar tu cuenta",
    description:
      "Cierra tu sesión en todas partes y elimina tus métodos de inicio de sesión (llaves de acceso, app de autenticación, códigos de recuperación), tu configuración de notificaciones y las notificaciones de la app. Sales de todos los negocios de los que eres miembro; sus datos se quedan con ellos.",
    ownerNote: "El último dueño de un negocio primero lo cierra (Configuración → Negocio) o nombra dueño a otro miembro.",
    platformNote: "Los miembros del equipo de la plataforma salen del equipo (Administración → Equipo) antes de eliminar su cuenta.",
    action: "Eliminar la cuenta…",
    dialogTitle: "¿Eliminar tu cuenta?",
    dialogDescription: "Esto no se puede deshacer. Más adelante puedes volver a registrarte con el mismo correo o teléfono, como una cuenta nueva.",
    confirm: "Eliminar la cuenta",
    deleting: "Eliminando…",
    lastOwner: "Eres el último dueño de {names}. Primero cierra el negocio en su Configuración → Negocio, o nombra dueño a otro miembro.",
    lastBrandOwner: "Eres el único dueño de la marca {names}. Primero nombra dueño de la marca a otra persona.",
    lastOwnerUnnamed: "Eres el último dueño de un negocio o una marca. Primero ciérralo o nombra dueño a otra persona.",
    platformTeam: "Los miembros del equipo de la plataforma salen del equipo (Administración → Equipo) antes de eliminar su cuenta.",
  },
  deletions: {
    title: "Negocios eliminados",
    description: "Negocios de los que eras dueño que se cerraron y eliminaron. Cada certificado indica qué se eliminó, cuándo y qué conserva la ley.",
    reasonOwner: "Cerrado por un dueño",
    reasonUnpaid: "Cerrado tras terminar la suscripción sin pago",
    inProgress: "Eliminándose",
    completedOn: "Eliminado el {date}",
    startedOn: "La eliminación empezó el {date}",
    certificate: "Certificado (PDF)",
    downloading: "Descargando…",
  },
};
