/** `supportAccess.*` texts of platform support in a cabinet, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { supportAccessEn } from "./supportAccess.en";

export const supportAccessEs: Translation<typeof supportAccessEn> = {
  label: "Acceso del soporte de la plataforma",
  owner: {
    title: "El soporte de la plataforma está viendo tu panel",
    who: "{name}: “{reason}”",
    reason: "Motivo: “{reason}”",
    until: "hasta las {time}",
    readOnly: "El soporte solo puede mirar; no se puede cambiar nada sin ti.",
    end: "Terminar acceso",
    endTitle: "¿Terminar el acceso del soporte de la plataforma?",
    endDescription:
      "El soporte sale de tu panel de inmediato, y su permiso para hacer cambios también termina.",
    ended: "El soporte de la plataforma ya no tiene acceso",
    allow: "Permitir cambios al soporte",
    allowHint:
      "Por ejemplo, si le pediste que configurara el asistente por ti. Termina solo.",
    allowedUntil: "El soporte puede hacer cambios hasta las {time}",
    hours: "Durante cuánto tiempo",
    hourOptions: {
      one: "{count} hora",
      other: "{count} horas",
    },
    dayOption: "Un día",
    weekOption: "Una semana",
    allowed: "El soporte puede hacer cambios",
    stopped: "El soporte vuelve a poder solo mirar",
    staff: "Solo un dueño puede terminar el acceso o permitir cambios al soporte.",
  },
  support: {
    title: "Estás viendo {name} como soporte de la plataforma",
    readOnly: "Solo lectura: los cambios se rechazan.",
    canWrite: "Cambios permitidos por el dueño hasta las {time}",
    until: "El acceso termina a las {time}",
    leave: "Salir del panel",
    left: "Saliste del panel",
  },
};
