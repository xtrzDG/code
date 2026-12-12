/** `mfa.*` texts of two-factor sign-in, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { mfaEn } from "./mfa.en";

export const mfaEs: Translation<typeof mfaEn> = {
  secondStep: {
    title: "Inicio de sesión en dos pasos",
    description:
      "Abre tu app de autenticación e ingresa el código de 6 dígitos que muestra para Assistant Workshop.",
    code: "Código de la app",
    recoveryDescription:
      "Ingresa uno de los códigos de recuperación que guardaste. Cada código funciona una sola vez.",
    recoveryCode: "Código de recuperación",
    recoveryHint: "12 letras y dígitos, por ejemplo {example}",
    useRecovery: "Usar un código de recuperación",
    useApp: "Usar la app de autenticación",
    verify: "Iniciar sesión",
    verifying: "Verificando…",
    startOver: "Volver a iniciar sesión",
  },
  enrollment: {
    title: "Configura el inicio de sesión en dos pasos",
    description:
      "Los administradores de la plataforma también inician sesión con un código de una app de autenticación. Configúrala ahora: lleva un minuto, y en los próximos inicios de sesión solo se te pedirá el código.",
    start: "Configurar ahora",
    starting: "Preparando…",
  },
  setup: {
    title: "Configura una app de autenticación",
    stepInstall:
      "Instala una app de autenticación en tu celular: Google Authenticator, Microsoft Authenticator, 1Password u otra.",
    stepScan: "Escanea este código QR con la app o escribe la clave.",
    stepCode: "Ingresa el código de 6 dígitos que muestra la app.",
    qrLabel: "Código QR para la app de autenticación",
    key: "Clave",
    copyKey: "Copiar la clave",
    code: "Código de la app",
    confirm: "Activar",
    confirming: "Activando…",
  },
  recovery: {
    title: "Guarda tus códigos de recuperación",
    description:
      "Si pierdes tu celular, inicia sesión con uno de estos códigos en lugar de la app. Cada código funciona una sola vez. Solo se muestran ahora: guárdalos en un gestor de contraseñas o imprímelos.",
    copy: "Copiar",
    download: "Descargar",
    fileHeading:
      "Códigos de recuperación de Assistant Workshop para {account}. Cada código funciona una sola vez.",
    saved: "Guardé los códigos en un lugar seguro",
    continue: "Continuar",
  },
  stepUp: {
    title: "Confirma que eres tú",
    description: "Esta acción necesita una nueva confirmación.",
    totp: "Ingresa el código de tu app de autenticación.",
    loginCode: "Enviamos un código a {destination}. Ingrésalo aquí.",
    sending: "Enviando un código…",
    code: "Código",
    confirm: "Confirmar",
    confirming: "Verificando…",
    resend: "Enviar un código nuevo",
    confirmed: "Confirmado. Lo hacemos ahora.",
  },
  errors: {
    wrongCode: "El código es incorrecto o ya se usó. Prueba con el código más reciente.",
    expired: "Este inicio de sesión venció. Empieza de nuevo.",
    tooManyAttempts: "Demasiados códigos incorrectos. Vuelve a iniciar sesión.",
    codeFormat: "Ingresa los 6 dígitos",
  },
};
