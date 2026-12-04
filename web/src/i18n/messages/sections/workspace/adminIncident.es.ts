/** `adminIncident.*` texts of "Record incident" on the platform admin's System page, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminIncidentEn } from "./adminIncident.en";

export const adminIncidentEs: Translation<typeof adminIncidentEn> = {
  title: "Registrar incidente",
  description:
    "Cada negocio afectado recibe una entrada en su registro de auditoría. Una violación de datos personales también envía el aviso de la sección 12.1 del DPA a los dueños de esos negocios.",
  kind: "Tipo de incidente",
  severity: "Gravedad",
  severityHint: "SEV1: la mayoría de los clientes no recibe respuestas, o los datos salieron de la plataforma. SEV2: un canal o una función no funciona para muchos. SEV3: pocos negocios, o existe una alternativa.",
  severityBreach: "Una violación de datos personales siempre es SEV1.",
  name: "Título",
  nameHint: "Una línea para el registro, sin nombres de clientes.",
  startedAt: "Inicio",
  detectedAt: "Detección",
  detectedHint: "Cuándo se enteró la plataforma; vacío por ahora. En una violación, el plazo de 48 horas para el aviso corre desde aquí.",
  timeZone: "Los horarios están en la zona horaria de tu dispositivo.",
  businesses: "Negocios afectados",
  businessesHint: "ID de los negocios (business_…) o enlaces a sus páginas en Clientes, uno por línea.",
  scope: {
    legend: "Qué negocios",
    listed: "Los negocios de la lista de abajo",
    all: "Todos los negocios de la plataforma",
    allHint:
      "Se registra de inmediato; después el proceso en segundo plano recorre todos los negocios por lotes: cada uno recibe su entrada de auditoría y, en una violación, sus dueños reciben el aviso. El registro muestra hasta dónde llegó.",
  },
  announcement: {
    offer: "Publicar también un aviso de estado",
    offerHint: "Se muestra desde ahora en la página pública de estado y en el banner de cada panel; resuélvelo en esta página cuando termine el incidente.",
    title: "Aviso de estado",
  },
  breach: {
    title: "Aviso a los dueños",
    description:
      "Los dueños lo reciben por correo electrónico, o por SMS si no tiene dirección, en el idioma de su panel. El inglés es obligatorio; agrega el italiano para que cada dueño lo lea en su idioma.",
    subjects: "Personas afectadas (aprox.)",
    records: "Registros afectados (aprox.)",
    language: "Idioma del aviso",
    complete: "completo",
    partial: "incompleto",
    fields: {
      nature: "Qué ocurrió",
      subject_categories: "Categorías de personas",
      record_categories: "Categorías de registros",
      likely_consequences: "Consecuencias probables",
      measures: "Medidas adoptadas o propuestas",
    },
  },
  submit: "Registrar incidente",
  submitBreach: "Registrar y avisar a los dueños",
  saving: "Registrando…",
  errors: {
    required: "Completa este campo.",
    title: "Escribe de 3 a 160 caracteres.",
    future: "Este horario está en el futuro.",
    order: "La detección no puede ser anterior al inicio.",
    businessIds: "No es un ID de negocio: {tokens}",
    tooManyBusinesses: "Como máximo 1000 negocios.",
    count: "Un número entero de 0 a 1 000 000 000.",
    noticeRequired: "El aviso en inglés es obligatorio.",
    noticeIncomplete: "Completa los cinco textos de este idioma, o ninguno.",
  },
};
