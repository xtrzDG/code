/** `tunnel.*` texts of the setup tunnel's frame, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { tunnelEn } from "./tunnel.en";

export const tunnelEs: Translation<typeof tunnelEn> = {
  pageTitle: "Crea tu asistente de IA",
  newAssistant: "Nuevo asistente",
  railLabel: "Pasos de la configuración",
  steps: {
    business: "Tu negocio",
    place: "Dónde estás",
    offer: "Lo que ofreces",
    hours: "Horario y reservas",
    people: "Quién ayuda",
    channels: "Dónde escriben los clientes",
    try: "Pruébalo",
    launch: "Lanzamiento",
  },
  stepOf: "Paso {number} de {total}",
  stepState: {
    done: "listo",
    skipped: "omitido",
    current: "estás aquí",
    todo: "pendiente",
  },
  announce: "Paso {number} de {total}: {title}",
  announceFinale: "Tu asistente está en vivo",
  back: "Atrás",
  continue: "Continuar",
  skip: "Omitir por ahora",
  enterHint: "o presiona Enter",
  exit: "Guardar y salir",
  saving: "Guardando…",
  saved: "Guardado",
  saveFailed: "Todavía no se guardó",
  ownerOnlyTitle: "El dueño está creando el asistente",
  ownerOnlyText: "Solo un dueño de {business} puede configurarlo. Las conversaciones, reservas y solicitudes aparecerán en el panel cuando esté en vivo.",
  openCabinet: "Abrir el panel",
};
