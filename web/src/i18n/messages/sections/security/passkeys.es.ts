/** `passkeys.*` texts of passkeys in Account → Security, at sign-in and step-up, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { passkeysEn } from "./passkeys.en";

export const passkeysEs: Translation<typeof passkeysEn> = {
  title: "Llaves de acceso",
  description:
    "Confirma que eres tú con tu huella, tu rostro o el PIN del dispositivo en lugar de un código. Una llave de acceso solo funciona en este sitio, así que no se puede robar con phishing.",
  recommended: "El segundo factor más seguro: agrega una llave de acceso en cada dispositivo que uses.",
  unavailable:
    "Las llaves de acceso no están disponibles en este momento. Usa la app de autenticación de abajo.",
  unsupported:
    "Este navegador no puede usar llaves de acceso. Abre el panel en otro navegador o usa la app de autenticación.",
  empty: "Todavía no hay llaves de acceso.",
  add: "Agregar una llave de acceso",
  adding: "Esperando a tu dispositivo…",
  added: "Llave de acceso agregada",
  addedOn: "Agregada el {date}",
  lastUsed: "Último uso: {date}",
  neverUsed: "Todavía sin usar",
  synced: "Sincronizada entre tus dispositivos",
  suspended:
    "Rechazada: podría estar en uso una copia de esta llave de acceso. Quítala y vuelve a agregarla.",
  name: "Nombre",
  rename: "Cambiar nombre",
  renameLabel: "Cambiar nombre de {name}",
  renameTitle: "Cambiar el nombre de la llave de acceso",
  renameHint: "Por ejemplo, el dispositivo o el administrador de contraseñas que la guarda.",
  renamed: "Se cambió el nombre de la llave de acceso",
  save: "Guardar",
  remove: "Quitar",
  removeLabel: "Quitar {name}",
  removeTitle: "¿Quitar esta llave de acceso?",
  removeDescription:
    "Ya no podrás iniciar sesión con ella. Quítala también del dispositivo.",
  removed: "Llave de acceso quitada",
  signIn: {
    use: "Usar una llave de acceso",
    waiting: "Esperando tu llave de acceso…",
    description: "Confirma con la llave de acceso de este dispositivo o de tu teléfono.",
    useCode: "Usar un código",
    usePasskey: "Usar una llave de acceso",
    unsupported:
      "Este navegador no puede usar llaves de acceso, y tu cuenta no tiene un código con el que iniciar sesión en su lugar. Abre el panel en un navegador compatible con llaves de acceso.",
    noWay:
      "No hay forma de terminar de iniciar sesión aquí: tu cuenta no tiene ahora una llave de acceso que sirva ni códigos de recuperación. Pide ayuda al soporte de la plataforma para volver a entrar.",
  },
  enrollment: {
    description:
      "Los administradores inician sesión con un segundo factor. Una llave de acceso es lo más seguro: agrega una ahora o configura una app de autenticación.",
    add: "Agregar una llave de acceso",
    useApp: "Configurar una app de autenticación",
    passkeyRequired:
      "Los administradores de la plataforma inician sesión con una llave de acceso, que no se puede robar con phishing: agrega una ahora en este dispositivo o en tu teléfono.",
    passkeyOnly:
      "Los administradores de la plataforma protegen su cuenta con una llave de acceso, y este navegador no puede crearla. Abre el panel en un navegador compatible con llaves de acceso.",
  },
  stepUp: {
    use: "Confirmar con una llave de acceso",
    description:
      "Confirma con la llave de acceso de este dispositivo o de tu teléfono. No se envía nada.",
    orCode: "o escribe un código",
  },
  errors: {
    cancelled: "La solicitud de la llave de acceso se canceló o expiró. Vuelve a intentarlo.",
    alreadyAdded: "Este dispositivo ya guarda una llave de acceso para tu cuenta.",
    wrongSite:
      "Las llaves de acceso solo funcionan en la dirección habitual del panel. Ábrelo ahí y vuelve a intentarlo.",
    unsupported:
      "Este navegador no puede usar llaves de acceso. Prueba otro navegador o usa un código.",
    rejected: "No se pudo confirmar la llave de acceso. Vuelve a intentarlo.",
    suspended:
      "Se rechazó esta llave de acceso: podría estar en uso una copia. Inicia sesión de otra forma y luego quítala.",
    unavailable: "Las llaves de acceso no están disponibles aquí. Usa un código.",
    adminPasskeyOnly:
      "Los administradores de la plataforma inician sesión con su llave de acceso, no con la app de autenticación. Usa la llave de acceso, o un código de recuperación si la perdiste.",
  },
};
