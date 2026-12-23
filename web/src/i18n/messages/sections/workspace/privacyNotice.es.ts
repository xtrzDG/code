/** `privacyNotice.*`: the platform's default privacy notice for a business's chat, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { privacyNoticeEn } from "./privacyNotice.en";

export const privacyNoticeEs: Translation<typeof privacyNoticeEn> = {
  title: "Aviso de privacidad",
  subtitle: "Cómo trata {business} lo que usted escribe en su chat",
  whoTitle: "Quién responde",
  who: "{business} responde los mensajes con un asistente de IA, en su sitio web, en esta página y en las apps de mensajería. Assistant Workshop proporciona el asistente y trata sus mensajes por cuenta de {business}, que decide qué se hace con ellos.",
  whatTitle: "Qué se guarda",
  whatMessages: "Lo que usted escribe en el chat y las respuestas del asistente.",
  whatContacts: "Su nombre, número de teléfono o correo electrónico, si los proporciona (por ejemplo, para una reserva o para que le devuelvan la llamada).",
  whatBrowser: "Una clave aleatoria en el almacenamiento de su navegador, para que el chat continúe donde lo dejó. El chat no usa cookies.",
  whatTechnical: "Datos técnicos como su dirección IP, que se guardan poco tiempo para proteger el chat contra abusos.",
  whyTitle: "Para qué",
  why: "Para responder a sus preguntas, registrar reservas y solicitudes, y pasar la conversación al personal de {business} cuando usted pide hablar con una persona o el asistente no puede ayudarle.",
  sharedTitle: "Quién lo ve",
  shared: "El personal de {business}. Para redactar las respuestas, el texto de la conversación lo procesa el proveedor del modelo de IA con el que funciona el asistente, solo con ese fin.",
  keptTitle: "Durante cuánto tiempo",
  kept:
    "{business} conserva las conversaciones durante {conversations} desde su último mensaje; después se eliminan automáticamente. Los registros de las consultas del asistente a la IA se conservan durante {modelRecords}. Puede pedir en cualquier momento que se eliminen los suyos.",
  callsTitle: "Llamadas telefónicas",
  callsRecorded: "Cuando usted llama a {business}, responde su asistente de IA. La llamada se graba y se transcribe; el personal de {business} puede escuchar la grabación y leer la transcripción.",
  callsNotRecorded:
    "Cuando usted llama a {business}, responde su asistente de IA. La llamada no se graba; al terminar, el audio se elimina y solo se conserva una transcripción escrita, sin números de teléfono, direcciones de correo electrónico ni números de tarjeta o de cuenta.",
  callsNotice: "Al inicio de la llamada, el asistente avisa de que la llamada se graba.",
  callsConsent: "Al inicio de la llamada, el asistente avisa de que la llamada se graba y de que usted puede rechazar la grabación.",
  callsDecline: "Puede decir en cualquier momento que no desea que se grabe la llamada. La llamada continúa; al terminar, el audio se elimina y solo se conserva una transcripción escrita, sin números de teléfono, direcciones de correo electrónico ni números de tarjeta o de cuenta.",
  callsKept: "{business} conserva las grabaciones y las transcripciones de las llamadas durante {recordings}; después se eliminan automáticamente.",
  rightsTitle: "Sus opciones",
  rights: "Puede preguntar a {business} qué datos guarda sobre usted y pedir que los corrija o los elimine: escriba en el chat o contacte directamente con el negocio. El asistente puede equivocarse, así que confirme los datos importantes (precios, horarios) con el negocio.",
  minorsTitle: "Menores",
  minors:
    "Este chat no está pensado para menores de 14 años: un menor de esa edad solo puede usarlo con el consentimiento de su padre, madre o tutor (la ley italiana lo exige para los servicios de IA). Si usted tiene menos de 14 años, pida a su padre, madre o tutor que escriba por usted.",
  platformNote: "Este es el aviso predeterminado de la plataforma Assistant Workshop. {business} puede publicar uno propio.",
  backToChat: "Volver al chat",
};
