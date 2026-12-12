/** `security.*` texts of Account → Security and the team's two-factor requirement, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { securityEn } from "./security.en";

export const securityEs: Translation<typeof securityEn> = {
  title: "Seguridad",
  description: "Cómo inicias sesión en el panel.",
  menu: "Seguridad",
  back: "A mis negocios",
  required: {
    business:
      "Este negocio pide a todo su equipo iniciar sesión con una app de autenticación. Configúrala abajo y luego continúa.",
    admin:
      "Las páginas de administración requieren iniciar sesión con una app de autenticación. Configúrala abajo, o confirma con ella, y luego continúa.",
    adminPasskey: "Las páginas de administración requieren una llave de acceso. Agrega una abajo y luego continúa.",
    continue: "Continuar",
  },
  suggestion: {
    title: "Protege tu negocio con un segundo paso",
    body: "Tu panel guarda los nombres, teléfonos y conversaciones de tus clientes. Con un segundo paso, un código de inicio de sesión robado no basta para abrirlo.",
    passkey: "Una llave de acceso: la huella, el rostro o el bloqueo de pantalla de tu celular o computadora.",
    app: "O una app de autenticación: un código de seis dígitos después del código de inicio de sesión.",
    setUp: "Configurar ahora",
    later: "Ahora no",
    reminder: "Te lo volveremos a preguntar en tu próximo inicio de sesión hasta que lo configures.",
  },
  app: {
    title: "App de autenticación",
    description:
      "Después del código de inicio de sesión, el panel también pide un código de una app en tu celular. Aunque alguien consiga tu código de inicio de sesión, no podrá entrar.",
    on: "Activada",
    off: "Desactivada",
    pending: "Configuración sin terminar",
    since: "Activada: {date}",
    lastUsed: "Último código: {date}",
    setUp: "Configurar",
    finishSetup: "Terminar la configuración",
    remove: "Desactivar",
    removeTitle: "¿Desactivar la app de autenticación?",
    removeDescription:
      "Al iniciar sesión solo se volverá a pedir el código de inicio de sesión, y tus códigos de recuperación dejarán de funcionar.",
    removeAdmin:
      "Como administrador de la plataforma, en el próximo inicio de sesión se te pedirá configurarla otra vez.",
    removed: "La app de autenticación está desactivada",
    adminRequired: "Los administradores de la plataforma siempre inician sesión con una app de autenticación.",
    turnedOn: "La app de autenticación está activada",
  },
  codes: {
    title: "Códigos de recuperación",
    description:
      "Para un celular o una llave de seguridad perdidos: cada código reemplaza una vez a tu segundo factor.",
    left: {
      one: "Queda {count} código sin usar",
      other: "Quedan {count} códigos sin usar",
    },
    none: "No quedan códigos sin usar. Genera otros nuevos.",
    renew: "Generar códigos nuevos",
    renewTitle: "¿Generar códigos de recuperación nuevos?",
    renewDescription: "Tus códigos actuales dejan de funcionar de inmediato.",
    renewing: "Preparando…",
  },
  session: {
    title: "Esta sesión",
    twoFactor: "Sesión iniciada con un código de inicio de sesión y un segundo factor.",
    oneFactor: "Sesión iniciada solo con un código de inicio de sesión.",
    upgrade: "Confirmar con tu segundo factor",
    upgraded: "Esta sesión ahora cuenta como iniciada con dos factores",
  },
  team: {
    title: "Inicio de sesión en dos pasos para el equipo",
    description:
      "Todos los que abran este negocio deben iniciar sesión con una app de autenticación además del código de inicio de sesión.",
    toggle: "Exigir una app de autenticación",
    on: "Obligatoria para todos",
    off: "No obligatoria",
    without: {
      one: "{count} persona todavía no tiene app de autenticación: no podrá abrir el negocio hasta que la configure en Cuenta → Seguridad.",
      other:
        "{count} personas todavía no tienen app de autenticación: no podrán abrir el negocio hasta que la configuren en Cuenta → Seguridad.",
    },
    everyone: "Todos tienen una app de autenticación.",
    ownFirst:
      "Primero inicia sesión con tu propia app de autenticación: configúrala o confirma con ella en Cuenta → Seguridad.",
    openSecurity: "Abrir Seguridad",
    ownerOnly: "Solo un dueño puede cambiar esto.",
    saved: "Guardado",
  },
  recordings: {
    title: "Grabaciones de llamadas",
    description:
      "Las grabaciones contienen la voz de quienes llaman y lo que dijeron. Un dueño siempre puede escucharlas; el personal, solo si lo permites aquí.",
    toggle: "El personal puede escuchar las grabaciones de llamadas",
    on: "Pueden escucharlas el personal y los dueños",
    off: "Solo pueden escucharlas los dueños",
    saved: "Guardado",
  },
};
