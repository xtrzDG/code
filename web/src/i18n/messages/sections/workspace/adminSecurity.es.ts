/** `adminSecurity.*` texts of the platform admin's Encryption keys page, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { adminSecurityEn } from "./adminSecurity.en";

export const adminSecurityEs: Translation<typeof adminSecurityEn> = {
  nav: "Claves de cifrado",
  title: "Claves de cifrado",
  description: "Las claves que cifran los tokens de canales y calendarios, y el paso de cada token guardado a la clave más reciente.",
  ring: {
    title: "Llavero",
    keyCount: "Claves en el llavero",
    single: "Una sola clave cifra y descifra todo. Para cambiarla, pon una clave nueva en primer lugar en ENCRYPTION_KEYS, despliega y luego vuelve a cifrar aquí.",
    several: {
      one: "La primera clave cifra todo lo nuevo; {count} clave anterior solo descifra lo que cifró. Vuelve a cifrar y luego quítala como indica el runbook.",
      other: "La primera clave cifra todo lo nuevo; {count} claves anteriores solo descifran lo que cifraron. Vuelve a cifrar y luego quítalas como indica el runbook.",
    },
  },
  run: {
    title: "Recifrado",
    description: "Cada token de canal y de calendario se vuelve a cifrar con la clave más reciente, y los webhooks de Telegram se vuelven a registrar con su secreto.",
    start: "Volver a cifrar los tokens guardados",
    confirmTitle: "¿Volver a cifrar todos los tokens guardados?",
    confirmBody:
      "El proceso en segundo plano vuelve a cifrar cada token de canal y de calendario con la clave más reciente y vuelve a registrar los webhooks de Telegram. Los clientes no notan nada. La ejecución queda anotada en el registro de auditoría.",
    confirm: "Volver a cifrar",
    starting: "Iniciando…",
    started: "Recifrado en cola",
    alreadyRunning: "Ya hay un recifrado en curso.",
    none: "Todavía no hay recifrados",
    noneDescription: "Ejecútalo después de poner una clave nueva en primer lugar en ENCRYPTION_KEYS. Con una sola clave solo verifica que cada token se pueda descifrar.",
    status: {
      queued: "En cola",
      running: "En curso",
      done: "Terminado",
      failed: "Fallido",
    },
    facts: {
      requested: "Solicitado",
      started: "Iniciado",
      finished: "Terminado",
      keys: "Claves en el llavero en ese momento",
      total: "Tokens verificados",
      current: "Ya con la clave más reciente",
      rotated: "Cifrados de nuevo",
      unreadable: "No se pueden descifrar",
      webhooksRenewed: "Webhooks de Telegram registrados de nuevo",
      webhooksFailed: "Webhooks de Telegram sin registrar",
    },
    verdict: {
      working: "El proceso está volviendo a cifrar. Esta página se actualiza sola.",
      clean: "Cada token guardado está cifrado con la clave más reciente. Las claves anteriores se pueden quitar cuando hayan vencido los enlaces de notificaciones y las grabaciones de llamadas que cifraron (consulta el runbook).",
      cleanSingle: "Cada token guardado se descifra con la única clave del llavero.",
      unreadable: {
        one: "{count} token no se puede descifrar con ninguna clave: su dueño debe volver a conectar ese canal.",
        other: "{count} tokens no se pueden descifrar con ninguna clave: sus dueños deben volver a conectar esos canales.",
      },
      webhooks: {
        one: "{count} webhook de Telegram no se pudo volver a registrar: vuelve a cifrar más tarde.",
        other: "{count} webhooks de Telegram no se pudieron volver a registrar: vuelve a cifrar más tarde.",
      },
      failed: "La ejecución se detuvo: {error}. Iníciala de nuevo; los tokens que ya pasó siguen pasados.",
      keysChanged: {
        one: "El llavero cambió después de esta ejecución ({then} clave entonces, {now} ahora): vuelve a cifrar.",
        other: "El llavero cambió después de esta ejecución ({then} claves entonces, {now} ahora): vuelve a cifrar.",
      },
    },
  },
};
