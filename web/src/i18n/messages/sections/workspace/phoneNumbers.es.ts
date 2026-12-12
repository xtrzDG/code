/** `phoneNumbers.*` texts of a phone number rented from the platform, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { phoneNumbersEn } from "./phoneNumbers.en";

export const phoneNumbersEs: Translation<typeof phoneNumbersEn> = {
  panel: {
    noNumber: "¿Todavía no tienes un número de teléfono para llamadas? Obtén uno con nosotros: responde con tu asistente desde el primer momento.",
    getNumber: "Obtener un número",
    rentedTitle: "Tu número con nosotros",
    monthly: "{price} al mes",
    answering: "Responde con tu asistente",
    connecting: "Conectando con tu asistente…",
    waitsForPublish: "Todavía no responde: publica tu asistente con las llamadas activadas y responderá en este número.",
    releasing: "En devolución",
    giveBackHint: "Para devolver el número, desconecta el canal de teléfono. Deja de cobrarse y vuelve al operador.",
    callsOnly: "Solo llamadas: los mensajes de texto enviados a este número no se leen.",
    requestTitle: "Número solicitado",
    requestText: "Un número {type} en {country}. Nuestro equipo lo gestiona y te escribe; puede tardar unos días hábiles.",
    requestTextCity: "Un número {type} en {country}, cerca de {city}. Nuestro equipo lo gestiona y te escribe; puede tardar unos días hábiles.",
    cancelRequest: "Cancelar la solicitud",
    requestCancelled: "Solicitud cancelada",
    ownerOnly: "Solo un dueño puede obtener un número.",
    loading: "Cargando tu número de teléfono…",
    disconnectReleases: "Al desconectar, {number} vuelve al operador para siempre: deja de cobrarse y es posible que el mismo número no vuelva a estar disponible.",
  },
  tunnel: {
    title: "Llamadas",
    text: "Obtén un número con nosotros y el asistente responderá las llamadas en él, en el idioma de tus clientes. También puedes hacerlo más tarde en la página Canales.",
  },
  dialog: {
    title: "Obtener un número de teléfono",
    description: "Un número en el país que elijas, que se cobra cada mes junto con tu plan.",
    country: "País",
    countriesNow: "Disponibles ya",
    countriesTeam: "Los gestiona nuestro equipo",
    type: "Tipo de número",
    city: "Ciudad o zona",
    cityHint: "Opcional: buscamos números cerca.",
    search: "Buscar números",
    searching: "Buscando números…",
    close: "Cerrar",
  },
  types: {
    local: "fijo",
    mobile: "celular",
    toll_free: "gratuito",
  },
  typeOptions: {
    local: "Fijo (una línea local de la ciudad)",
    mobile: "Celular",
    toll_free: "Gratuito (800)",
  },
  offers: {
    title: "Números que puedes obtener ya",
    price: "{price} al mes por cualquiera de ellos",
    none: "Ahora no hay números libres de este tipo allí. Prueba sin ciudad, con otro tipo o pregúntale a nuestro equipo.",
    take: "Elegir",
    takeLabel: "Elegir {number}",
  },
  confirm: {
    title: "¿Elegir {number}?",
    price: "Cuesta {price} al mes, que se cobran con tu plan a partir de hoy.",
    channel: "Se convierte en tu canal de teléfono y responde con tu asistente.",
    giveBack: "Puedes devolverlo cuando quieras desconectando el canal de teléfono.",
    callsOnly: "Solo recibe llamadas: los mensajes de texto que se le envíen no se leen.",
    take: "Elegir el número",
    back: "Volver a la lista",
    done: "{number} es tuyo",
  },
  request: {
    requires_documents: "En este país, el regulador pide los documentos de tu negocio antes de asignar un número. Nuestro equipo lo gestiona contigo.",
    on_request: "Aquí nuestro equipo gestiona a mano los números de este tipo.",
    ask: "Preguntar a nuestro equipo",
    sent: "Solicitud enviada: nuestro equipo te escribirá",
  },
  refusals: {
    numberTaken: "Alguien acaba de elegir este número. Busca de nuevo y elige otro.",
    priceChanged: "El precio de este tipo de número cambió. Busca de nuevo para ver el precio nuevo.",
    paymentMethodRequired: "Los números requieren un plan pagado o una tarjeta guardada. Agrega una tarjeta o paga en Facturación y luego elige el número.",
  },
};
