/** `accessibility.*`: the accessibility statement (/[locale]/accessibility), in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { accessibilityEn } from "./accessibility.en";

export const accessibilityEs: Translation<typeof accessibilityEn> = {
  nav: "Accesibilidad",
  description:
    "Qué tan accesibles son el sitio web de la plataforma, las páginas de chat y de reserva de los negocios y el panel de los dueños, qué no es accesible todavía y cómo informar de una barrera.",
  title: "Declaración de accesibilidad",
  lead: "{operator} quiere que todas las personas, incluidas las personas con discapacidad, puedan usar su servicio. Esta declaración abarca este sitio web, las páginas de chat y el chat del sitio web de los negocios, las páginas de reserva de los clientes y el panel de los dueños.",
  operatorFallback: "El proveedor de este servicio",
  basis:
    "Sigue el modelo publicado por AgID (la Agencia para la Italia Digital) y los requisitos de accesibilidad de la Ley Europea de Accesibilidad (Directiva (UE) 2019/882) y de la Ley italiana 4/2004.",
  statusTitle: "Situación de cumplimiento",
  statusText:
    "El servicio cumple parcialmente las Pautas de Accesibilidad para el Contenido Web (WCAG) 2.2 en el nivel AA, el nivel al que remite la norma europea EN 301 549. Cumplir parcialmente significa que algunas partes todavía no satisfacen del todo estos requisitos; las que conocemos se enumeran a continuación.",
  limitationsTitle: "Contenido que todavía no es accesible",
  limitations: {
    legalLanguage:
      "Los textos legales (términos del servicio, política de privacidad, declaración de cookies y acuerdo de tratamiento de datos) se publican solo en inglés; las versiones en italiano están en preparación. Mientras tanto, escríbenos o llámanos a través de los contactos de abajo y te explicamos en italiano cualquier cláusula, por escrito o por teléfono.",
    userContent:
      "Las fotos y los archivos que los negocios o sus clientes envían en una conversación, y los textos que escriben los propios negocios, pueden no tener una descripción en texto o una estructura clara: no podemos revisar todo lo que publican. Pide la misma información al negocio por teléfono o por mensaje, o pídenos que le transmitamos tu solicitud.",
    thirdParty:
      "Las páginas de otros servicios a los que lleva la plataforma no están cubiertas por esta declaración: la verificación contra bots al iniciar sesión (Cloudflare Turnstile), las páginas de pago (Flitt, Stripe) y los sitios web propios de los negocios. Si la verificación contra bots te impide avanzar, escríbenos y te ayudamos a iniciar sesión; en lugar de un pago en línea, puedes pedirle al negocio otra forma de pago.",
    audit:
      "Todavía no se ha hecho una auditoría manual completa con tecnologías de apoyo (como los lectores de pantalla), así que pueden quedar barreras que los controles automáticos no detectan. Infórmanos de cualquier barrera que encuentres: respondemos en un plazo de 30 días y te decimos cómo obtener mientras tanto lo que necesitabas.",
  },
  methodTitle: "Cómo se preparó esta declaración",
  methodText:
    "Se basa en una autoevaluación del proveedor, no en una auditoría de un experto independiente. La herramienta axe-core revisa automáticamente las páginas públicas, la página de chat, el chat del sitio web, la página de reserva y las páginas del panel según sus reglas WCAG 2.0, 2.1 y 2.2 en los niveles A y AA (las páginas públicas y las del panel, tanto con el tema claro como con el oscuro). Las herramientas automáticas solo encuentran una parte de los posibles problemas.",
  dateText: "Esta declaración se preparó el {date} y se revisa al menos una vez al año y cada vez que el servicio cambia de forma significativa.",
  feedbackTitle: "Comentarios y contacto",
  feedbackText:
    "Si encuentras una barrera, o necesitas algo del servicio en otro formato, dinos en qué página fue y qué falló. Respondemos en un plazo de 30 días.",
  feedbackEmail: "Escribe a {email}.",
  feedbackContact: "Usa los contactos de la página Contacto.",
  contactLink: "Contacto",
  enforcementTitle: "Procedimiento de aplicación",
  enforcementText:
    "Si nuestra respuesta no te satisface, o no la recibiste en un plazo de 30 días, puedes comunicarlo a AgID (la Agencia para la Italia Digital), la autoridad que supervisa la accesibilidad digital en Italia, mediante su formulario en línea.",
  enforcementLink: "Informar a AgID (form.agid.gov.it)",
  technologiesTitle: "Tecnologías",
  technologiesText:
    "El servicio se basa en HTML, CSS, JavaScript y WAI-ARIA, y está pensado para las versiones actuales de Chrome, Edge, Firefox y Safari en computadoras y celulares.",
};
