/** `nichePage.*` texts of the public page for one kind of business, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { nichePageEn } from "./nichePage.en";

export const nichePageEs: Translation<typeof nichePageEn> = {
  metaTitle: "{niche}: un asistente de IA para llamadas y mensajes",
  metaDescription: "{description} El asistente responde de día y de noche en los idiomas de tus clientes, toma reservas y solicitudes, y pasa los casos complejos a tu equipo.",
  breadcrumb: "Tipos de negocio",
  eyebrow: "Un asistente de IA para este tipo de negocio",
  title: "{niche}: cada llamada y cada mensaje, respondidos",
  lead: "El asistente sabe lo que suelen preguntar los clientes de este tipo de negocio, responde con tus propios precios y reglas, y nunca se inventa nada.",
  primary: "Crea tu asistente",
  secondary: "Probar la demo",
  doesTitle: "Lo que hace aquí el asistente",
  books: "Reserva: {resource}, según tus horarios y lugares libres",
  noBookings: "Toma pedidos y solicitudes con los datos que necesita tu equipo",
  answers: "Responde preguntas sobre precios, horarios y reglas en el idioma del cliente",
  handoff: "Pasa las quejas y las peticiones fuera de lo común a una persona, con un breve resumen",
  sensitive: "Las preguntas delicadas (salud, seguridad, temas legales) siempre van a una persona: el asistente no da consejos sobre ellas",
  integrationsTitle: "Funciona con",
  plansTitle: "Planes adecuados",
  plansText: "Los negocios como este suelen empezar con {plans}. Todos los planes tienen prueba gratis.",
  pricingLink: "Ver los precios",
  demoTitle: "Habla con un asistente de demostración",
  demoText: "Un negocio de demostración de este tipo responde como uno real; no se reserva nada de verdad.",
  otherTitle: "Otros tipos de negocio",
  notFound: "No existe ese tipo de negocio.",
};
