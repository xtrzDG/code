/** `callSettings.*` texts of Settings → Calls, in Italian (draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { callSettingsEn } from "./callSettings.en";

export const callSettingsIt: Translation<typeof callSettingsEn> = {
  description: "Cosa succede dopo ogni chiamata: un riepilogo per il tuo personale e un messaggio a chi ha chiamato senza ricevere risposta.",
  summaries: {
    title: "Riepiloghi delle chiamate",
    description:
      "Dopo ogni chiamata, le chat del personale su Telegram e WhatsApp ricevono chi ha chiamato, cosa voleva, come si è conclusa la chiamata e tutto ciò che l'assistente ha detto e che non si trova nei tuoi dati. Le chiamate rimaste senza risposta vengono segnalate su ogni canale, così qualcuno richiama.",
    toggle: "Invia un riepilogo dopo ogni chiamata",
    contactsHint: "Chi li riceve: i contatti del personale in Impostazioni → Notifiche.",
    openContacts: "Contatti del personale",
    turnedOff: "I riepiloghi delle chiamate sono disattivati",
  },
  textBack: {
    title: "Messaggio dopo una chiamata persa",
    description:
      "Quando chi chiama non riesce a parlare con nessuno (la linea è occupata, nessuno risponde, riaggancia presto, l'assistente non può prendere la chiamata o nessuno risponde a un trasferimento), gli scriviamo entro un paio di minuti, nella sua lingua. La sua risposta prosegue come conversazione WhatsApp in Conversazioni.",
    toggle: "Scrivi a chi ha chiamato senza ricevere risposta",
    template: "Nome del modello WhatsApp",
    templateHint: "Il nome del modello di utilità approvato sul tuo numero WhatsApp: lettere latine minuscole, cifre e trattini bassi.",
    templateInvalid: "Usa solo lettere latine minuscole, cifre e trattini bassi.",
    marketingTemplate: "Meta classifica questo modello come marketing. Il messaggio dopo una chiamata persa è un messaggio di servizio: indica un modello di utilità senza promozioni.",
    sms: "Invia un SMS quando WhatsApp non è possibile",
    smsHint: "Dal mittente SMS della piattaforma, quando il numero non ha WhatsApp o il modello viene rifiutato.",
    smsNeedsTextBack: "Prima attiva i messaggi a chi ha chiamato senza ricevere risposta.",
    rules: "Ogni chiamante riceve al massimo un messaggio al giorno. Non scriviamo ai clienti che hanno scelto di non ricevere messaggi o che ti stanno già scrivendo.",
    turnedOff: "I messaggi a chi ha chiamato senza ricevere risposta sono disattivati",
    smsTurnedOff: "Gli SMS a chi ha chiamato senza ricevere risposta sono disattivati",
    readiness: {
      whatsapp: "Chi chiama riceve il tuo modello WhatsApp.",
      sms: "Chi chiama riceve un SMS.",
      none: "Non si può ancora inviare nulla: collega WhatsApp e indica il nome del modello, oppure consenti gli SMS.",
      noneWithoutSms: "Non si può ancora inviare nulla: collega WhatsApp e indica il nome del modello approvato.",
      off: "I messaggi dopo le chiamate perse sono disattivati.",
    },
    whatsappMissing: "WhatsApp non è collegato.",
    connectWhatsapp: "Collega WhatsApp",
    smsMissing: "Gli SMS non sono disponibili al momento. Contatta l'assistenza.",
    smsNoSender:
      "Gli SMS non possono essere inviati finché il numero SMS della piattaforma è in attesa dell'approvazione degli operatori telefonici. Fino ad allora scriviamo a chi ha chiamato solo su WhatsApp.",
    smsNeedsRegistration:
      "Gli SMS a chi ti chiama non sono disponibili: nel tuo paese gli operatori accettano messaggi aziendali solo da un mittente registrato a nome della tua attività, che non offriamo ancora. Scriviamo a chi ha chiamato su WhatsApp.",
  },
  recording: {
    title: "Registrazione delle chiamate",
    description:
      "È disattivata finché non la attivi tu. Quando è attiva, l'audio di ogni chiamata resta disponibile per l'ascolto nella scheda della chiamata, per il tempo indicato in Impostazioni → Privacy. Quando è disattivata, l'audio viene eliminato subito dopo la chiamata e la trascrizione viene conservata senza numeri di telefono, di carta e di conto né indirizzi e-mail.",
    toggle: "Registra le chiamate",
    noticeTitle: "Cosa sente chi chiama all'inizio di ogni chiamata",
    noticeGreeting: "Buongiorno! Risponde l'assistente IA di {business}.",
    noticeRecorded: "La chiamata viene registrata. Se non desidera la registrazione, lo dica pure e continueremo senza registrare.",
    noticeOperator: "Per parlare con un membro dello staff, dica «operatore».",
    noticePrivacy: "{business} è titolare del trattamento dei suoi dati e li usa solo per gestire la sua richiesta. Per l'informativa privacy completa, mi chieda il link o consulti la nostra pagina web.",
    noticeHint: "In ogni lingua della tua attività. Chi chiama può rifiutare la registrazione e la chiamata prosegue senza; chi è titolare dei suoi dati, per cosa li usa e dove leggere l'informativa completa vengono detti sia che tu registri sia che non registri.",
    turnedOff: "La registrazione delle chiamate è disattivata",
    stateOn: "Attiva",
    stateOff: "Disattivata",
  },
  transfers: {
    title: "Trasferimenti al personale",
    description:
      "Solo per i casi rari, durante l'orario di apertura: un reclamo, una questione urgente che deve gestire il tuo personale, o chi insiste per parlare con una persona dopo che l'assistente ha provato ad aiutare. Ogni altra richiesta di una persona diventa una richiesta di richiamata in Conversazioni. Dopo il trasferimento la piattaforma vocale può continuare a trattare la chiamata, perciò informa prima il personale che risponde a queste chiamate. Della parte della chiamata con il personale non conserviamo nulla: né trascrizione, né riepilogo, né registrazione.",
    descriptionItaly:
      "Solo per i casi rari, durante l'orario di apertura: un reclamo, una questione urgente che deve gestire il tuo personale, o chi insiste per parlare con una persona dopo che l'assistente ha provato ad aiutare. Ogni altra richiesta di una persona diventa una richiesta di richiamata in Conversazioni. Dopo il trasferimento la piattaforma vocale può continuare a trattare la chiamata, perciò il diritto del lavoro italiano (art. 4 dello Statuto dei lavoratori) chiede che il personale che risponde a queste chiamate ne sia informato prima. Della parte della chiamata con il personale non conserviamo nulla: né trascrizione, né riepilogo, né registrazione.",
    confirm: "Trasferisci le chiamate al personale nei casi rari",
    confirmHint: "Disattivato per impostazione predefinita. Attivandolo confermi che il personale che risponde alle chiamate trasferite è stato informato.",
    confirmedOn: "Attivato il {date}",
    number: "Numero del personale per i trasferimenti",
    numberHint: "Qualsiasi paese e formato. Se resta vuoto, le chiamate vanno al cellulare di un responsabile in Impostazioni → Notifiche.",
    goesTo: "Le chiamate vanno a",
    numberRule: "Solo un cellulare o un fisso del tuo paese o di un paese dell'UE, mai un numero a tariffa maggiorata, a costo condiviso o satellitare.",
    numberRuleEu: "Solo un cellulare o un fisso del tuo paese o di un altro paese dell'UE, mai un numero a tariffa maggiorata, a costo condiviso o satellitare.",
    openContacts: "Numeri del personale",
    noticeTemplate: "Modello di informativa per il personale",
    turnedOff: "I trasferimenti al personale sono disattivati",
    readiness: {
      ready: "Nei casi rari chi chiama viene trasferito al tuo personale durante l'orario di apertura.",
      off: "Trasferimenti disattivati: chi ha bisogno di una persona lascia una richiesta di richiamata in Conversazioni.",
      noNumber: "Nessun numero del personale a cui passare le chiamate: aggiungine uno qui sopra.",
    },
  },
  template: {
    title: "Testo del modello",
    description:
      "Crea in Meta Business Manager un modello WhatsApp di utilità con questo testo, con una traduzione per ogni lingua; il suo unico parametro è il nome della tua attività. Chi chiama lo riceve nella sua lingua, oppure in inglese se manca la traduzione.",
    body: "Testo per il modello",
    languages: {
      one: "{count} lingua",
      other: "{count} lingue",
    },
  },
  history: {
    title: "Ultimi messaggi dopo le chiamate perse",
    description: "Gli ultimi 20 chiamanti che non hanno ricevuto risposta e cosa è stato inviato loro.",
    empty: "Ancora nessuna chiamata persa",
    emptyDescription: "Qui compariranno i chiamanti che non ricevono risposta.",
    hiddenNumber: "Numero privato",
    openConversation: "Apri la conversazione",
    notSentBecause: "Non inviato: {reason}",
    statuses: {
      queued: "In invio",
      sent: "Inviato",
      failed: "Non consegnato",
      skipped: "Non inviato",
    },
    channels: {
      whatsapp: "WhatsApp",
      sms: "SMS",
    },
    reasons: {
      no_answer: "Nessuna risposta",
      busy: "Linea occupata",
      abandoned: "Ha riagganciato prima della risposta",
      line_failed: "Chiamata non connessa",
      not_started: "L'assistente non ha potuto prendere la chiamata",
      no_speech: "Ha riagganciato senza parlare",
      transfer_unanswered: "Trasferimento senza risposta",
      callback_requested: "Ha chiesto di essere richiamato",
    },
    skipReasons: {
      turned_off: "i messaggi dopo le chiamate perse erano disattivati",
      opted_out: "il cliente ha scelto di non ricevere messaggi",
      already_texted: "ha già ricevuto un messaggio oggi",
      daily_limit: "è stato raggiunto il limite giornaliero",
      in_conversation: "ti sta già scrivendo",
      no_channel: "nessun canale da cui inviare",
      not_live: "l'assistente non era online",
      no_caller_number: "il numero era privato",
      too_late: "la chiamata è stata segnalata troppo tardi",
    },
  },
};
