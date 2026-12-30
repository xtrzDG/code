/** `knowledgeWebsite.*` in Spanish: importing from the website (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { knowledgeWebsiteEn } from "./knowledgeWebsite.en";

export const knowledgeWebsiteEs: Translation<typeof knowledgeWebsiteEn> = {
  website: {
    tabsLabel: "Qué importar",
    tabMenu: "Menú o lista de precios",
    tabWebsite: "Desde tu sitio web",
    title: "Importar desde tu sitio web",
    description:
      "Indica la dirección de tu sitio. Leemos hasta 15 de sus páginas (menú, precios, servicios, preguntas y horario de atención) y te mostramos lo que encontramos antes de cambiar nada.",
    address: "Dirección del sitio web",
    addressHint: "Tu propio sitio, por ejemplo https://la-mia-trattoria.it",
    start: "Leer mi sitio web",
    starting: "Iniciando…",
    safety: "Solo se leen las páginas públicas. Nada les llega a los clientes hasta que revises los elementos y los agregues.",
    progressLabel: "Leyendo tu sitio web",
    queued: "Empieza en un momento…",
    opening: "Abriendo {host}…",
    reading: "Leyendo la página {current} de {total}",
    found: { one: "{count} elemento encontrado hasta ahora", other: "{count} elementos encontrados hasta ahora" },
    leaveHint: "Puedes salir de esta página: la importación sigue y lo que encuentre te espera aquí.",
    doneTitle: { one: "Se encontró {count} elemento en tu sitio web", other: "Se encontraron {count} elementos en tu sitio web" },
    doneDescription: {
      one: "Se leyó {count} página. Revisa los elementos antes de agregarlos.",
      other: "Se leyeron {count} páginas. Revisa los elementos antes de agregarlos.",
    },
    review: "Revisar lo encontrado",
    waitingTitle: "Te esperan elementos de tu sitio web",
    waitingDescription: { one: "{count} elemento encontrado en {host}.", other: "{count} elementos encontrados en {host}." },
    nothingTitle: "No se encontró nada para importar",
    nothingDescription:
      "Las páginas no tenían menú, precios, servicios, preguntas ni horario de atención que pudiéramos leer. Prueba otra dirección o agrega los elementos a mano.",
    another: "Probar otra dirección",
    sourcePage: "De {page}",
    errors: {
      required: "Escribe la dirección de tu sitio web",
      address: "Escribe una dirección web como https://la-mia-trattoria.it",
      failedTitle: "No se pudo leer el sitio web",
      notPublic: "Este no es un sitio web público. Usa la dirección que tus clientes abren en su navegador.",
      notHttp: "Usa una dirección web que empiece con http:// o https://.",
      port: "No se pueden leer direcciones con un puerto como :8080. Usa la dirección habitual de tu sitio.",
      credentials: "Quita el nombre de usuario y la contraseña de la dirección.",
      unknownHost: "No se encontró ningún sitio web en esta dirección. Revisa cómo está escrita.",
      timeout: "El sitio web tardó demasiado en responder. Vuelve a intentarlo en unos minutos.",
      unreachable: "No se pudo abrir el sitio web. Revisa la dirección y que el sitio esté en línea.",
      httpStatus: "El sitio web respondió con el error {status}. Revisa la dirección.",
      unreadable: "La dirección se abrió, pero no como una página web que podamos leer (es un archivo o es demasiado grande). Prueba con la dirección de tu página de inicio.",
      reader: "El servicio de lectura no está disponible en este momento. Vuelve a intentarlo más tarde.",
      interrupted: "La importación se detuvo antes de terminar. Vuelve a iniciarla.",
      running: "Ya se está leyendo tu sitio web. Espera a que termine esa importación.",
      tooMany: "Tu sitio web se importó 10 veces en la última hora. Vuelve a intentarlo más tarde.",
    },
  },
};
