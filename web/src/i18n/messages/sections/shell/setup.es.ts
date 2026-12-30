/** `setup.*` texts of creating the assistant before it exists, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { setupEn } from "./setup.en";

export const setupEs: Translation<typeof setupEn> = {
  navEntry: "Crea tu asistente de IA",
  navEntryHint: "Paso a paso, unos 20 minutos",
  eyebrow: "{business}",
  title: "Creemos tu asistente de IA",
  description:
    "Cuéntanos sobre tu negocio en unos pocos pasos sencillos. Prepararemos un asistente que responde a tus clientes de día y de noche, toma reservas y te llama cuando hace falta una persona.",
  start: "Crea tu asistente de IA",
  continue: "Seguir creándolo",
  progress: { one: "{done} de {total} paso completado", other: "{done} de {total} pasos completados" },
  duration: "Unos 20 minutos. Puedes parar y volver cuando quieras.",
  stagesLabel: "Cómo funciona",
  stages: {
    business: {
      title: "Cuéntanos sobre tu negocio",
      description: "Contactos, horario de atención y lo que ofreces.",
    },
    rules: {
      title: "Enséñale tus reglas",
      description: "Reservas, respuestas a preguntas frecuentes y cuándo llamarte.",
    },
    meet: {
      title: "Conoce a tu asistente",
      description: "Pruébalo en un chat y luego actívalo para tus clientes.",
    },
  },
  staffTitle: "Se está creando el asistente",
  staffDescription:
    "El dueño de {business} lo está configurando. Las conversaciones, reservas y solicitudes aparecerán aquí en cuanto esté listo.",
};
