/** `tunnelBusiness.*` texts of the tunnel's first two steps, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { tunnelBusinessEn } from "./tunnelBusiness.en";

export const tunnelBusinessEs: Translation<typeof tunnelBusinessEn> = {
  first: {
    title: "Prueba tu primer servicio",
    description: "Añade un servicio y su precio. Tu asistente responderá aquí a la pregunta de un cliente en una prueba privada.",
    choose: "Elige tu tipo de negocio",
    service: "Nombre del servicio o producto",
    invalidPrice: "Introduce un precio en la moneda indicada.",
    loadError: "No se pudieron cargar las opciones del negocio.",
    retry: "No se pudo completar la prueba. Inténtalo de nuevo para continuar desde el último paso guardado.",
    try: "Guardar y probar",
    question: "¿Cuánto cuesta \"{service}\"?",
    temporaryName: "Mi negocio",
    checklist: "Completar la configuración",
    full: "Abrir la configuración completa",
    details: "Revisar los datos del negocio",
    call: "Llámame",
    calling: "Llamada de prueba solicitada",
  },
  business: {
    title: "¿Cómo se llama tu negocio?",
    text: "Crearemos un asistente que atiende a tus clientes por ti, de día y de noche.",
    name: "Nombre del negocio",
    namePlaceholder: "Por ejemplo, Trattoria da Marco",
    kindTitle: "¿A qué te dedicas?",
    kindHint: "Elige la opción más parecida. Define qué pregunta, reserva y sabe tu asistente.",
    kindFixed: "Lo elegiste al crear el asistente; no se puede cambiar.",
    legalReview: "Los negocios de este tipo pasan una breve revisión legal antes de que el asistente salga en vivo.",
    detailsTitle: "Una cosa más que los clientes siempre preguntan",
    errors: {
      name: "Escribe el nombre de tu negocio.",
      kind: "Elige a qué se dedica tu negocio.",
    },
  },
  place: {
    title: "¿Dónde estás?",
    text: "Tu país define la moneda, la zona horaria y los idiomas de tus clientes. Ya completamos lo que pudimos.",
    country: "País",
    countryHint: "Precios en {currency}",
    countryFixed: "El país no se puede cambiar una vez creado el asistente.",
    city: "Ciudad",
    cityPlaceholder: "Por ejemplo, Monterrey",
    address: "Dirección",
    addressPlaceholder: "Calle y número",
    addressHint: "El asistente les explica a los clientes cómo encontrarte.",
    addressOptional: "opcional",
    languages: "Idiomas en que te escriben tus clientes",
    languagesHint: "El asistente responde a cada cliente en su idioma, entre estos.",
    defaultLanguage: "Primer saludo en",
    timezone: "Zona horaria",
    creating: "Creando tu asistente…",
    errors: {
      country: "Elige tu país.",
      city: "Escribe tu ciudad: les dice a los clientes y al asistente dónde estás.",
      languages: "Elige al menos un idioma.",
      address: "Escribe tu dirección: los clientes la necesitan para encontrarte.",
      restricted: "No se pueden crear negocios de este país.",
    },
  },
};
