import type { Messages } from "../translate";
import { documentsEs } from "./sections/documents/es";
import { insightsEs } from "./sections/insights";
import { contentEs } from "./sections/content";
import { workspaceEs } from "./sections/workspace";
import { shellEs } from "./sections/shell";
import { setupFlowEs } from "./sections/setup";
import { assistantFlowEs } from "./sections/assistant";
import { securityFlowEs } from "./sections/security";
import { helpEs } from "./sections/help";
import { siteEs } from "./sections/site";
import { customersSectionEs } from "./sections/customers";
import { brandsSectionEs } from "./sections/brands";
import { referralsSectionEs } from "./sections/referrals";
import { growthSectionEs } from "./sections/growth";
import { nichesSectionEs } from "./sections/niches";
import { onboardingEs } from "./onboarding/es";
import { landingEs } from "./landing/es";

/**
 * Spanish texts (neutral Latin American Spanish, "tú" for the owner): a
 * draft awaiting a native speaker's review (config.ts, NEEDS_REVIEW_LOCALES).
 * Keys as in en.ts.
 */
export const es: Messages = {
  common: {
    appName: "Assistant Workshop",
    tagline: "Tu asistente de IA de primera línea",
    save: "Guardar",
    saving: "Guardando…",
    saved: "Guardado",
    cancel: "Cancelar",
    close: "Cerrar",
    retry: "Reintentar",
    loading: "Cargando…",
    edit: "Editar",
    delete: "Eliminar",
    done: "Listo",
    yes: "Sí",
    no: "No",
    optional: "opcional",
    select: "Selecciona…",
    search: "Buscar",
    requestId: "ID de la solicitud: {id}",
    typeToConfirm: "Escribe {text} para confirmar",
    undo: "Deshacer",
    deliveryProblem: "No se pudo enviar. Si sigue pasando, contacta al soporte.",
  },
  language: {
    label: "Idioma de la interfaz",
  },
  theme: {
    label: "Tema",
    dark: "Oscuro",
    light: "Claro",
    system: "Sistema",
  },
  nav: {
    mainNavigation: "Navegación principal",
    skipToContent: "Ir al contenido",
    allBusinesses: "Todos los negocios",
    bookings: "Reservas",
    knowledge: "Conocimiento",
    channels: "Canales",
    admin: "Plataforma",
  },
  shell: {
    switchBusiness: "Cambiar de negocio",
    signedInAs: "Sesión iniciada como {name}",
    signOut: "Cerrar sesión",
    signingOut: "Cerrando sesión…",
    platformAdmin: "Administración de la plataforma",
  },
  auth: {
    aboutLink: "Qué hace el asistente →",
    title: "Iniciar sesión",
    subtitle: "Escribe tu número de teléfono o tu correo y te enviaremos un código. ¿Eres nuevo? La cuenta se crea automáticamente.",
    methodLabel: "Iniciar sesión con",
    methodPhone: "Teléfono",
    methodEmail: "Correo",
    country: "País",
    phone: "Número de teléfono",
    phoneWithCountry: "Elige un país o introduce el número completo con su prefijo internacional.",
    phonePlaceholder: "Número sin el código de país",
    phoneHint: "Sirve cualquier formato: con o sin +{code}.",
    email: "Correo electrónico",
    emailPlaceholder: "tu@ejemplo.com",
    sendCode: "Recibir un código",
    sendingCode: "Enviando…",
    codeTitle: "Escribe el código",
    codeSentTo: {
      email: "Enviamos un código de 6 dígitos a {destination} por correo.",
      sms: "Enviamos un código de 6 dígitos a {destination} por SMS.",
      whatsapp: "Enviamos un código de 6 dígitos a {destination} por WhatsApp.",
      telegram: "Enviamos un código de 6 dígitos a {destination} por Telegram.",
    },
    code: "Código",
    codeHint: "El código es válido durante {minutes} min.",
    verify: "Iniciar sesión",
    verifying: "Verificando…",
    resendIn: "Puedes pedir un nuevo código en {seconds} s",
    resend: "Enviar un nuevo código",
    codeResent: "Un nuevo código va en camino",
    sendByChannelInstead: "¿No te llegó? Envíalo por {channel}",
    changeDestination: "Usar otro número o correo",
    sessionExpired: "Tu sesión terminó. Vuelve a iniciar sesión.",
    countryUnavailable: "no disponible",
    botCheck: {
      title: "Un paso más",
      hint: "Confirma que no eres un robot y te enviaremos el código enseguida.",
      failed: "La verificación no se completó. Inténtalo una vez más.",
      unavailable: "No se pudo cargar la verificación. Revisa la conexión o desactiva los bloqueadores de contenido y vuelve a cargar la página.",
    },
    deliveryChannels: {
      sms: "SMS",
      whatsapp: "WhatsApp",
      telegram: "Telegram",
      email: "correo",
    },
    errors: {
      phoneRequired: "Escribe tu número de teléfono",
      phoneInvalid: "Esto no parece un número de teléfono",
      emailInvalid: "Escribe un correo electrónico válido",
      codeInvalid: "Escribe los 6 dígitos del mensaje",
      wrongCode: "El código es incorrecto o venció. Revísalo o pide uno nuevo.",
      tooManyAttempts: "Demasiados intentos. Espera un poco y pide un nuevo código.",
      resendTooSoon: "Acabamos de enviar un código. Espera 30 segundos antes de pedir otro.",
      countryRestricted: "El registro no está disponible en este país. Puedes iniciar sesión con tu correo.",
      cannotReceive: "Este número no puede recibir códigos. Usa un número de celular o inicia sesión con tu correo.",
    },
  },
  businesses: {
    title: "Tus negocios",
    subtitle: "Cada negocio tiene su propio asistente, perfil y canales.",
    emptyTitle: "Todavía no tienes negocios",
    emptyDescription: "Crea tu primer negocio: elige un sector y un país, y nosotros configuramos el resto.",
    name: "Nombre del negocio",
    role: {
      owner: "Dueño",
      staff: "Personal",
      agency: "Agencia",
    },
    status: {
      onboarding: "Completando el perfil",
      testing: "En configuración",
      live: "En vivo",
      paused: "En pausa",
    },
  },
  pages: {
    bookings: { description: "Las reservas con su estado; agrega una a mano." },
    knowledge: { description: "Menú, servicios, precios y respuestas; preguntas de clientes que quedaron sin respuesta." },
    channels: { description: "Mensajería, desvío de llamadas y el chat del sitio web." },
    billing: { description: "Plan, uso del paquete, facturas y pago." },
    admin: { title: "Plataforma", description: "Todos los clientes, su estado, su uso y su margen." },
  },
  ...onboardingEs,
  ...landingEs,
  errors: {
    title: "Algo salió mal",
    description: "Vuelve a intentarlo. Si sigue pasando, envíanos el ID de la solicitud.",
    notFoundTitle: "Página no encontrada",
    notFoundDescription: "La página no existe o no tienes acceso a ella.",
    backHome: "A mis negocios",
    twoFactorRequired:
      "Un negocio aquí pide a su equipo iniciar sesión con una app de autenticación. Configura una en Cuenta → Seguridad, vuelve a iniciar sesión e inténtalo de nuevo.",
    platformBrake: {
      paused:
        "La plataforma pausó por ahora el trabajo de IA de todos los asistentes. No se inició nada; vuelve a intentarlo más tarde.",
      budgetStop:
        "La plataforma detuvo el trabajo de IA de todos los asistentes por el resto del día. No se inició nada; vuelve a intentarlo más tarde.",
      held: "La plataforma está retrasando por ahora el trabajo de IA de todos los asistentes. Vuelve a intentarlo más tarde.",
    },
    codes: {
      not_found: "No se encontró, o no tienes acceso.",
      validation_failed: "Revisa los datos que escribiste.",
      conflict: "Esto no coincide con el estado actual. Actualiza la página e inténtalo de nuevo.",
      authentication_required: "Vuelve a iniciar sesión.",
      access_denied: "No tienes permiso para esta acción.",
      rate_limited: "Demasiados intentos. Espera un poco y vuelve a intentarlo.",
      payload_too_large: "Es demasiado grande para enviarlo. Elige un archivo más pequeño o acorta el texto.",
      external_service_error: "Un servicio externo no responde. Vuelve a intentarlo en un minuto.",
      internal_error: "Error del servidor. Ya estamos al tanto.",
      backend_unavailable: "No se puede conectar con el servidor. Revisa la conexión y vuelve a intentarlo.",
      network_error: "Sin conexión. Revisa tu internet y vuelve a intentarlo.",
      forbidden_origin: "La solicitud se bloqueó por motivos de seguridad. Vuelve a cargar la página.",
      unknown_error: "Algo salió mal. Vuelve a intentarlo.",
    },
  },
  validation: {
    required: "Completa este campo",
    url: "Escribe un enlace completo que empiece con https://",
    number: "Escribe un número",
    positive: "Escribe un número mayor que cero",
    wholeNumber: "Escribe un número entero",
    durationRange: "Escribe de 5 a 720 minutos",
    time: "Escribe la hora como HH:MM",
    tooLong: "El texto es demasiado largo",
    hoursOverlap: "Los intervalos de este día se superponen",
  },
  ...insightsEs,
  ...contentEs,
  ...workspaceEs,
  ...shellEs,
  ...setupFlowEs,
  ...assistantFlowEs,
  ...securityFlowEs,
  ...documentsEs,
  ...helpEs,
  ...siteEs,
  ...customersSectionEs,
  ...referralsSectionEs,
  ...brandsSectionEs,
  ...growthSectionEs,
  ...nichesSectionEs,
};
