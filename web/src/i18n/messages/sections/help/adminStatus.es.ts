/** `adminStatus.*` texts of the admin's status announcements, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminStatusEn } from "./adminStatus.en";

export const adminStatusEs: Translation<typeof adminStatusEn> = {
  title: "Avisos de la página de estado",
  description: "Lo que dicen la página de estado pública y el aviso arriba de cada panel. Cada cambio queda en el registro de auditoría.",
  create: "Nuevo aviso",
  openPage: "Abrir la página de estado",
  none: "Todavía no hay avisos",
  noneDescription: "Escribe uno cuando una parte de la plataforma no funcione, vaya lenta o esté por entrar en mantenimiento.",
  status: {
    active: "Activo",
    resolved: "Resuelto",
  },
  edit: "Actualizar",
  resolve: "Resolver",
  resolveTitle: "¿Marcar este aviso como resuelto?",
  resolveBody: "El aviso desaparece de todos los paneles, y la página de estado lo muestra entre los incidentes pasados.",
  published: "Aviso publicado",
  saved: "Aviso actualizado",
  resolvedToast: "Aviso resuelto",
  form: {
    createTitle: "Nuevo aviso",
    editTitle: "Actualizar el aviso",
    description: "Los propietarios lo ven de inmediato en la página de estado y arriba de su panel.",
    level: "Nivel",
    levelHints: {
      info: "Un comunicado: ninguna parte de la plataforma aparece como afectada.",
      maintenance: "Trabajo planificado: indica una hora de inicio para anunciarlo con antelación.",
      degraded: "Funciona, pero más lento o con algunas fallas.",
      outage: "No funciona. Los propietarios no pueden ocultar este aviso.",
    },
    components: "Partes afectadas",
    componentsHint: "Mientras esté activo, cada parte elegida muestra este nivel en la página de estado.",
    textLabel: "Texto en {language}",
    textHint: "El inglés es obligatorio. Los propietarios cuyo idioma quede vacío leen el texto en inglés.",
    startsAt: "Inicio",
    startsAtHint: "Vacío: ahora. Una hora posterior anuncia un trabajo planificado.",
    expectedEnd: "Fin previsto",
    timeZone: "Las horas están en la zona horaria de este dispositivo.",
    publish: "Publicar",
    save: "Guardar",
    saving: "Guardando…",
    errors: {
      textRequired: "Escribe el texto en inglés: al menos 3 caracteres.",
      textShort: "Al menos 3 caracteres, o déjalo vacío.",
      componentsRequired: "Elige al menos una parte afectada.",
      time: "Escribe una fecha y una hora.",
      endBeforeStart: "El fin debe ser posterior al inicio y estar en el futuro.",
      startTooLate: "El inicio puede ser como máximo dentro de 60 días.",
    },
  },
};
