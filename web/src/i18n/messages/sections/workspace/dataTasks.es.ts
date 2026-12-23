/** `dataTasks.*` texts of the admin's post-deploy data tasks card, in Spanish (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { dataTasksEn } from "./dataTasks.en";

export const dataTasksEs: Translation<typeof dataTasksEn> = {
  title: "Tareas de datos después de un despliegue",
  description: {
    one: "Migraciones de documentos y rellenos de columnas de búsqueda que el worker de lotes ejecuta solo, en lotes de {size} fila. La siguiente versión se promueve solo cuando todas las tareas están terminadas.",
    other: "Migraciones de documentos y rellenos de columnas de búsqueda que el worker de lotes ejecuta solo, en lotes de {size} filas. La siguiente versión se promueve solo cuando todas las tareas están terminadas.",
  },
  open: {
    one: "{count} tarea abierta",
    other: "{count} tareas abiertas",
  },
  allDone: "Todas las tareas están terminadas",
  failed: "Fallidas: {count}",
  stalled: "Atascadas desde hace más de un día: {count}",
  settled: "No hay workers de otra versión en ejecución: las tareas se ejecutan ahora.",
  waiting: "Esperando a que se detengan los workers de {releases} (unos {time}).",
  waitingUnnamed: "Esperando a que se detengan los workers de una versión sin nombre (unos {time}).",
  none: "Esta versión no tiene tareas de datos.",
  openCaption: "Tareas de datos abiertas",
  doneCaption: "Tareas de datos terminadas",
  showDone: {
    one: "Mostrar {count} tarea terminada",
    other: "Mostrar {count} tareas terminadas",
  },
  hideDone: "Ocultar las tareas terminadas",
  columns: {
    task: "Tarea",
    status: "Estado",
    progress: "Avance",
    when: "Cuándo",
    actions: "Acciones",
  },
  kinds: {
    migrate_documents: "Reescribir documentos a la versión {version}",
    backfill_lookup: "Rellenar la columna de búsqueda",
  },
  statuses: {
    pending: "En espera",
    running: "En ejecución",
    done: "Terminada",
    failed: "Fallida",
  },
  lists: {
    customers: "Lista de clientes",
    knowledge: "Lista de conocimiento",
  },
  holdsBack: "Retiene: {lists}",
  rows: { one: "{scanned} de unas {estimate} fila", other: "{scanned} de unas {estimate} filas" },
  rowsUnknown: { one: "{scanned} fila revisada", other: "{scanned} filas revisadas" },
  changed: { one: "Cambios: {count}, {batches} lote", other: "Cambios: {count}, {batches} lotes" },
  failedRows: { one: "{count} fila no se pudo actualizar: {keys}", other: "{count} filas no se pudieron actualizar: {keys}" },
  dueSince: "Pendiente desde {time}",
  doneAt: "Terminada {time}",
  lastBatch: "Último lote {time}",
  isStalled: "Atascada",
  retry: "Recorrer de nuevo",
  retried: "La tarea vuelve a recorrer su tabla.",
  indexing: {
    title: "Actualizando la búsqueda",
    body: "Durante unos minutos, algunas entradas más antiguas pueden faltar en esta lista.",
  },
};
