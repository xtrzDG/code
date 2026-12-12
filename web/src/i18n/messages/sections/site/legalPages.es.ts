/** `legalPages.*` texts of the public legal and contact pages, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { legalPagesEn } from "./legalPages.en";

export const legalPagesEs: Translation<typeof legalPagesEn> = {
  nav: {
    terms: "Términos del servicio",
    privacy: "Política de privacidad",
    dpa: "Acuerdo de tratamiento de datos",
    security: "Seguridad",
    contact: "Contacto",
  },
  descriptions: {
    terms: "Las condiciones en las que los negocios usan la plataforma de asistentes de IA: el servicio, el pago, la prueba gratis, la responsabilidad y la terminación del contrato.",
    privacy: "Qué datos personales trata la plataforma sobre los dueños de negocios y sus equipos, para qué, durante cuánto tiempo y cómo ejercer tus derechos.",
    dpa: "El acuerdo de tratamiento de datos que cada negocio acepta antes de salir en vivo: cómo se tratan los datos de los clientes por cuenta del negocio y con qué subencargados.",
    security: "Cómo protege la plataforma los datos: cifrado, control de acceso, copias de seguridad, monitoreo y cómo informar de una vulnerabilidad.",
    contact: "Quién presta la plataforma de asistentes de IA y cómo hablar con una persona: canales de soporte y datos del operador.",
  },
  footerLabel: "Aviso legal y contacto",
  draftTitle: "Borrador",
  draftText: "Un abogado todavía no ha revisado este texto, y los campos entre corchetes aún deben completarse. Se publica para que puedas leer lo que ofrecerá el servicio; tal como está redactado, todavía no está en vigor.",
  document: {
    upcoming: "Una nueva versión entra en vigor el {date}; ya está publicada.",
    otherLanguage: "Este texto todavía no está disponible en tu idioma; se muestra en {language}.",
    // A translated text: the English one binds (the DPA is accepted in English).
    translation: {
      title: "Traducción de cortesía",
      text: "Esta traducción se ofrece solo para tu comodidad. La versión en inglés es el texto jurídicamente vinculante y prevalece en caso de cualquier diferencia.",
      englishLink: "Leer la versión en inglés",
      showEnglish: "Ver la versión en inglés",
      showTranslation: "Ver la traducción",
    },
  },
  unavailable: "No se pudo cargar el texto en este momento. Inténtalo de nuevo más tarde.",
  dpaLead: "Cada negocio de la plataforma acepta este acuerdo en su panel antes de salir en vivo; establece cómo se tratan los datos de los clientes por cuenta del negocio.",
  related: "Otros documentos",
  contactTitle: "Contacto",
  contactLead: "Quién presta el servicio y cómo hablar con una persona.",
  // The operator line of every public page's footer and the top of the Terms and the Privacy Policy
  // ({name}, {id}, {address}: the registry's wording, never translated; src/lib/publicSite/operator.ts).
  operatorNotice: {
    title: "Operador del servicio",
    operatedBy: "{app} es operado por el empresario individual {name} (Georgia), ID {id}.",
    address: "Domicilio legal: {address}.",
    contact: "Contacto:",
    stripePayers:
      "Los clientes que pagan a través de Stripe (Estados Unidos, la Unión Europea e Israel) contratan con {name} como empresario individual (sole proprietor) en Estados Unidos, que recibe sus pagos y emite sus facturas.",
  },
  operatorTitle: "Operador",
  legalName: "Razón social",
  address: "Dirección",
  taxId: "Número de identificación fiscal",
  country: "País",
  email: "Correo electrónico",
  operatorMissing: "La dirección y los datos de registro del operador se publicarán aquí antes de que el servicio se abra a los clientes.",
  supportTitle: "Escríbenos",
  supportWhatsApp: "WhatsApp",
  supportTelegram: "Telegram",
  supportEmail: "Correo electrónico",
  supportMissing: "Los contactos de soporte aparecerán aquí antes de que el servicio se abra a los clientes.",
  securityReportTitle: "¿Encontraste una vulnerabilidad?",
  securityReportText: "Infórmanos de forma privada; cómo hacerlo se explica en nuestro security.txt.",
  securityReportLink: "Abrir las reglas para investigadores de seguridad",
};
