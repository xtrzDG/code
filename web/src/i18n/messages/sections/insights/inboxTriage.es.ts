/** `inboxTriage.*` in Spanish: density, keys and bulk actions in the inbox (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { inboxTriageEn } from "./inboxTriage.en";

export const inboxTriageEs: Translation<typeof inboxTriageEn> = {
  density: {
    label: "Filas",
    comfortable: "Amplias",
    compact: "Compactas",
  },
  resize: {
    label: "Ancho de la lista de conversaciones",
    hint: "Arrastra o usa las flechas. Con doble clic vuelve al ancho habitual.",
  },
  keys: {
    open: "Atajos de teclado",
    title: "Atajos de teclado",
    description: "Recorre la lista sin el mouse. Las teclas funcionan siempre que no estés escribiendo.",
    listHint: "J y K recorren la lista, E marca como resuelta, A toma la conversación, X la selecciona y el signo de interrogación muestra todas las teclas.",
    resolveNote: "Resuelta: una conversación que esperaba a una persona vuelve al asistente, y una solicitud abierta se marca como ganada. Puedes deshacerlo desde el mensaje que aparece a continuación.",
    actions: {
      next: "Conversación siguiente",
      previous: "Conversación anterior",
      open: "Abrir la conversación",
      resolve: "Marcar como resuelta",
      assign: "Tomarla: la atiendes tú",
      select: "Seleccionarla para una acción en grupo",
      search: "Buscar",
      help: "Mostrar estas teclas",
      clear: "Borrar la selección",
    },
  },
  select: {
    row: "Seleccionar la conversación con {name}",
    all: "Seleccionar todas las conversaciones con algo por resolver",
    count: {
      one: "{count} seleccionada",
      other: "{count} seleccionadas",
    },
    resolve: "Marcar como resueltas",
    clear: "Borrar selección",
  },
  resolved: {
    one: "{count} conversación resuelta",
    other: "{count} conversaciones resueltas",
  },
  resolvedPartly: "{done} de {total} resueltas. Alguien cambió las demás un momento antes; la lista muestra cómo están ahora.",
  undone: "Volvió a como estaba",
  undonePartly: "Algunas no pudieron volver atrás: alguien las cambió mientras tanto. La lista muestra cómo están ahora.",
  nothingToResolve: "Nada espera en esta conversación: ni una persona pendiente ni una solicitud abierta.",
  alreadyYours: "Ya atiendes tú esta conversación.",
  age: {
    now: "ahora",
    minutes: "{count} min",
    hours: "{count} h",
    days: "{count} d.",
  },
  details: {
    source: "Procedencia",
    assignee: "La atiende",
    lastMessage: "Último mensaje",
  },
};
