/** `publicPricing.*` texts of prices on the public site, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { publicPricingEn } from "./publicPricing.en";

export const publicPricingEs: Translation<typeof publicPricingEn> = {
  volume: {
    title: "¿Necesitas otro volumen? Crea tu plan",
    name: "Volumen personalizado",
    daily: "Un día típico × 30 días",
    exact: "Volumen mensual",
    direct: "Indicar totales mensuales",
    estimate: "Estimar por día",
    calls: "Llamadas al día",
    length: "Minutos por llamada",
    chats: "Chats al día",
    minutes: "Minutos al mes",
    dialogs: "Chats al mes",
    amount: "{price} al mes",
    included: "{minutes} min · {dialogs} chats · {rate} por minuto adicional",
    contact: "Contáctanos",
    required: "Usa números enteros e indica al menos un minuto o un chat.",
    large: "Para este volumen acordaremos el precio contigo.",
    current: "Plan actual",
    start: "Crear una cuenta",
  },
  converted: "{price} al mes en tu moneda",
  billedIn: "Los planes para este país se facturan en {currency}.",
  conversionNote: "Los importes con ≈ son solo orientativos: convertidos desde euros según {source}, a fecha del {date}; pagas en euros.",
  rateSources: {
    nbg: "el tipo de cambio oficial del Banco Nacional de Georgia",
    ecb: "el tipo de cambio de referencia del Banco Central Europeo",
    official: "los tipos de cambio oficiales de los bancos centrales",
    planning: "el tipo de cambio de planificación de la plataforma (no es un tipo de cambio bancario)",
  },
  setup: {
    title: "Configúralo tú o deja que lo hagamos nosotros",
    subtitle: "El asistente es el mismo en ambos casos. Eliges al suscribirte.",
    selfTitle: "Por tu cuenta",
    selfPrice: "Gratis",
    selfPoints: {
      guide: "Una guía de ocho pasos cortos, con respuestas listas para tu tipo de negocio",
      test: "Un chat de prueba y verificaciones automáticas antes del lanzamiento",
      channels: "Conectas los canales con ayuda paso a paso",
    },
    doneTitle: "Lo hacemos por ti",
    donePrice: "{price} una sola vez",
    donePoints: {
      knowledge: "Cargamos tus precios, menú y reglas a partir de tu sitio o tus archivos",
      channels: "Conectamos tus canales y el desvío de llamadas",
      launch: "Probamos el asistente contigo y lo lanzamos juntos",
    },
  },
  testimonials: {
    title: "Lo que dicen los dueños",
  },
};
