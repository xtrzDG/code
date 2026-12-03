/** `inbox.*` in Spanish: the team inbox (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { inboxEn } from "./inbox.en";

export const inboxEs: Translation<typeof inboxEn> = {
  title: "Bandeja de entrada",
  viewsLabel: "Mostrar conversaciones",
  views: {
    needs_person: "Atención humana",
    requests: "Solicitudes",
    mine: "Mías",
    unassigned: "Sin asignar",
    all: "Todas",
  },
  moreViews: "Más",
  moreViewsChosen: "Más: {view}",
  viewCount: {
    one: "{count} conversación",
    other: "{count} conversaciones",
  },
  empty: {
    needs_person: {
      title: "Nadie espera a una persona",
      description: "Cuando el asistente pasa una conversación a tu equipo, aparece aquí al instante.",
    },
    requests: {
      title: "No hay solicitudes abiertas",
      description: "Los banquetes, las visitas en grupo y otras solicitudes que recoge el asistente esperan aquí hasta que alguien se ocupe.",
    },
    mine: {
      title: "No tienes nada asignado",
      description: "Las conversaciones que tomas, o que te asignan, esperan aquí mientras necesiten al equipo.",
    },
    unassigned: {
      title: "Todo tiene a alguien",
      description: "Aquí aparecen las conversaciones que necesitan al equipo y que nadie está atendiendo.",
    },
    all: {
      title: "Todavía no hay conversaciones",
      description: "Las conversaciones aparecen aquí en cuanto los clientes le escriben o llaman al asistente.",
    },
  },
  showAll: "Ver todas las conversaciones",
  loading: "Cargando la bandeja de entrada…",
  listLabel: "Conversaciones",
  searchLabel: "Buscar en todas las conversaciones",
  searchPlaceholder: "Buscar nombre, teléfono, texto",
  filters: {
    open: "Filtros",
    openWithCount: "Filtros ({count})",
    title: "Filtros",
    description: "El periodo, el estado y las conversaciones de prueba se aplican a todas las conversaciones y a la búsqueda.",
    show: "Mostrar conversaciones",
    clear: "Quitar filtros",
  },
  clearSearch: "Borrar búsqueda",
  row: {
    unassigned: "Sin asignar",
    you: "Tú",
    notes: {
      one: "{count} nota",
      other: "{count} notas",
    },
    request: "Solicitud: {type}",
  },
  assign: {
    open: "Asignar",
    menuLabel: "Quién atiende esta conversación",
    handledBy: "La atiende {name}",
    handledByYou: "La atiendes tú",
    automatically: "Asignada automáticamente",
    nobody: "Todavía nadie la atiende",
    takeIt: "Tomarla",
    unassign: "Quitar asignación",
    you: "Tú",
    teammate: "Miembro del equipo",
    waiting: {
      one: "{count} en espera",
      other: "{count} en espera",
    },
    loading: "Cargando el equipo…",
    assigned: "Ahora {name} atiende esta conversación",
    taken: "Ahora tú atiendes esta conversación",
    cleared: "Ahora no está asignada a nadie",
    conflict: "Alguien más acaba de cambiar quién atiende esta conversación. Así está ahora.",
    colleague: "Un compañero atiende esta conversación. Pídele a un dueño que te la pase.",
    notMember: "Esa persona ya no está en el equipo.",
  },
};
