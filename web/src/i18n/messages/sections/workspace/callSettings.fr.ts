/** `callSettings.*` texts of Settings → Calls, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { callSettingsEn } from "./callSettings.en";

export const callSettingsFr: Translation<typeof callSettingsEn> = {
  description: "Ce qui se passe après chaque appel : un résumé pour votre personnel, et un message aux appelants qui n’ont pu joindre personne.",
  summaries: {
    title: "Résumés d’appels",
    description:
      "Après chaque appel, les chats du personnel sur Telegram et WhatsApp reçoivent qui a appelé, ce qu’il voulait, comment l’appel s’est terminé et tout ce que l’assistant a dit qui ne figure pas dans vos données. Les appelants qui n’ont pu joindre personne sont signalés sur chaque canal, pour que quelqu’un les rappelle.",
    toggle: "Envoyer un résumé après chaque appel",
    contactsHint: "Qui les reçoit : les contacts du personnel dans Paramètres → Notifications.",
    openContacts: "Contacts du personnel",
    turnedOff: "Les résumés d’appels sont désactivés",
  },
  textBack: {
    title: "Message après un appel manqué",
    description:
      "Quand un appelant ne parvient à joindre personne (ligne occupée, pas de réponse, il raccroche tôt, l’assistant ne peut pas prendre l’appel ou personne ne décroche un transfert), nous lui écrivons dans les deux minutes, dans sa langue. Sa réponse se poursuit en conversation WhatsApp dans la boîte de réception.",
    toggle: "Écrire aux appelants qui n’ont pu joindre personne",
    template: "Nom du modèle WhatsApp",
    templateHint: "Le nom du modèle utilitaire approuvé sur votre numéro WhatsApp : lettres latines minuscules, chiffres et tirets bas.",
    templateInvalid: "Utilisez uniquement des lettres latines minuscules, des chiffres et des tirets bas.",
    marketingTemplate: "Meta classe ce modèle comme marketing. Un message après un appel manqué est un message de service : indiquez un modèle utilitaire sans promotion.",
    sms: "Envoyer un SMS quand WhatsApp n’est pas possible",
    smsHint: "Depuis l’expéditeur SMS de la plateforme, quand le numéro n’a pas WhatsApp ou que le modèle est refusé.",
    smsNeedsTextBack: "Activez d’abord les messages aux appelants qui n’ont pu joindre personne.",
    rules: "Chaque appelant reçoit au plus un message par jour. Les clients qui ont refusé les messages, ou qui vous écrivent déjà, ne reçoivent rien.",
    turnedOff: "Les messages aux appelants qui n’ont pu joindre personne sont désactivés",
    smsTurnedOff: "Les SMS aux appelants qui n’ont pu joindre personne sont désactivés",
    readiness: {
      whatsapp: "Les appelants reçoivent votre modèle WhatsApp.",
      sms: "Les appelants reçoivent un SMS.",
      none: "Rien ne peut encore être envoyé : connectez WhatsApp et indiquez le nom du modèle, ou autorisez les SMS.",
      /** "none" while SMS is not available (the reason sits under the SMS switch). */
      noneWithoutSms: "Rien ne peut encore être envoyé : connectez WhatsApp et indiquez le nom du modèle approuvé.",
      off: "Les messages après un appel manqué sont désactivés.",
    },
    whatsappMissing: "WhatsApp n’est pas connecté.",
    connectWhatsapp: "Connecter WhatsApp",
    /** Why the SMS switch cannot be used (`sms_unavailable_reason`): no SMS provider. */
    smsMissing: "Les SMS ne sont pas disponibles pour le moment. Contactez le support.",
    /** The platform's SMS sender waits for the carriers' approval. */
    smsNoSender:
      "Les SMS ne peuvent pas être envoyés tant que le numéro SMS de la plateforme attend l’accord des opérateurs téléphoniques. D’ici là, les appelants reçoivent un message sur WhatsApp uniquement.",
    /** The business's country wants a sender registered per business (the US). */
    smsNeedsRegistration:
      "Les SMS à vos appelants ne sont pas disponibles : dans votre pays, les opérateurs n’acceptent les messages professionnels que d’un expéditeur enregistré au nom de votre établissement, ce que nous ne proposons pas encore. Les appelants reçoivent un message sur WhatsApp.",
  },
  recording: {
    title: "Enregistrement des appels",
    description:
      "Désactivé tant que vous ne l’activez pas. Activé, l’audio de chaque appel est conservé pour être écouté dans la fiche de l’appel, pendant la durée fixée dans Paramètres → Confidentialité. Désactivé, l’audio est supprimé juste après l’appel et la transcription est conservée sans numéros de téléphone, de carte ou de compte, ni adresses e-mail.",
    toggle: "Enregistrer les appels",
    noticeTitle: "Ce que les appelants entendent au début de chaque appel",
    noticeGreeting: "Bonjour, ici l’assistant IA de {business}.",
    noticeRecorded: "Cet appel est enregistré. Si vous ne le souhaitez pas, dites-le simplement et nous continuerons sans enregistrement.",
    noticeOperator: "Vous préférez parler à une personne ? Dites simplement « opérateur ».",
    noticePrivacy: "{business} est responsable de vos données et ne les utilise que pour traiter votre demande. Pour la politique de confidentialité complète, demandez-moi le lien ou consultez notre site web.",
    noticeHint: "Dans chaque langue de votre établissement. Les appelants peuvent refuser l’enregistrement et l’appel continue sans ; qui est responsable de leurs données, à quoi elles servent et où lire la politique de confidentialité complète sont annoncés, que vous enregistriez ou non.",
    turnedOff: "L’enregistrement des appels est désactivé",
    /** The card folded into a row on a phone: whether calls are recorded. */
    stateOn: "Activé",
    stateOff: "Désactivé",
  },
  transfers: {
    title: "Transferts au personnel",
    /** The card's description; a business in Italy reads `descriptionItaly`. */
    description:
      "Uniquement dans de rares cas, pendant vos heures d’ouverture : une réclamation, une affaire urgente que votre personnel doit traiter, ou un appelant qui insiste pour parler à une personne après que l’assistant a essayé de l’aider. Toute autre demande de parler à une personne devient une demande de rappel dans la boîte de réception. Après le transfert, la plateforme vocale peut encore traiter l’appel : prévenez donc à l’avance le personnel qui prend ces appels. Nous ne conservons rien de la partie de l’appel avec le personnel : ni transcription, ni résumé, ni enregistrement.",
    descriptionItaly:
      "Uniquement dans de rares cas, pendant vos heures d’ouverture : une réclamation, une affaire urgente que votre personnel doit traiter, ou un appelant qui insiste pour parler à une personne après que l’assistant a essayé de l’aider. Toute autre demande de parler à une personne devient une demande de rappel dans la boîte de réception. Après le transfert, la plateforme vocale peut encore traiter l’appel : le droit du travail italien (art. 4 du Statut des travailleurs) exige donc que le personnel qui prend ces appels en soit informé à l’avance. Nous ne conservons rien de la partie de l’appel avec le personnel : ni transcription, ni résumé, ni enregistrement.",
    /** The switch of transfers (off by default); turning it on confirms the staff notice. */
    confirm: "Transférer les appelants au personnel dans de rares cas",
    confirmHint: "Désactivé par défaut. L’activer confirme que le personnel qui prend les appels transférés a été informé.",
    confirmedOn: "Activé le {date}",
    number: "Numéro du personnel pour les transferts",
    numberHint: "Tous pays et formats acceptés. S’il reste vide, les appels vont au mobile d’un responsable indiqué dans Paramètres → Notifications.",
    /** The number transfers go to right now (the one above, else a manager's mobile). */
    goesTo: "Les appels vont vers",
    /** Which numbers calls go to (the API's rule): a business outside the EU; one in the EU reads `numberRuleEu`. */
    numberRule: "Uniquement un mobile ou un fixe de votre pays ou d’un pays de l’UE, jamais un numéro surtaxé, à coût partagé ou satellitaire.",
    numberRuleEu: "Uniquement un mobile ou un fixe de votre pays ou d’un autre pays de l’UE, jamais un numéro surtaxé, à coût partagé ou satellitaire.",
    openContacts: "Numéros du personnel",
    noticeTemplate: "Modèle d’information pour votre personnel",
    turnedOff: "Les transferts au personnel sont désactivés",
    readiness: {
      ready: "Dans de rares cas, les appelants sont transférés à votre personnel pendant vos heures d’ouverture.",
      off: "Transferts désactivés : un appelant qui a besoin d’une personne laisse une demande de rappel dans la boîte de réception.",
      noNumber: "Aucun numéro du personnel vers lequel transférer les appels : ajoutez-en un ci-dessus.",
    },
  },
  template: {
    title: "Texte du modèle",
    description:
      "Créez dans Meta Business Manager un modèle WhatsApp utilitaire avec ce texte, avec une traduction par langue ; son seul paramètre est le nom de votre établissement. Les appelants le reçoivent dans leur langue, ou en anglais s’il n’y a pas de traduction.",
    body: "Texte pour le modèle",
    /** The card folded into a row on a phone: how many translations it holds. */
    languages: {
      one: "{count} langue",
      other: "{count} langues",
    },
  },
  history: {
    title: "Derniers messages après appel manqué",
    description: "Les 20 derniers appelants qui n’ont pu joindre personne, et ce qui leur a été envoyé.",
    empty: "Aucun appel manqué pour l’instant",
    emptyDescription: "Les appelants qui ne parviennent à joindre personne apparaîtront ici.",
    hiddenNumber: "Numéro masqué",
    openConversation: "Ouvrir la conversation",
    notSentBecause: "Non envoyé : {reason}",
    statuses: {
      queued: "Envoi en cours",
      sent: "Envoyé",
      failed: "Non remis",
      skipped: "Non envoyé",
    },
    channels: {
      whatsapp: "WhatsApp",
      sms: "SMS",
    },
    reasons: {
      no_answer: "Pas de réponse",
      busy: "Ligne occupée",
      abandoned: "A raccroché avant la réponse",
      line_failed: "Appel non connecté",
      not_started: "L’assistant n’a pas pu prendre l’appel",
      no_speech: "A raccroché sans parler",
      transfer_unanswered: "Transfert sans réponse",
      callback_requested: "A demandé à être rappelé",
    },
    skipReasons: {
      turned_off: "les messages après appel manqué étaient désactivés",
      opted_out: "le client a refusé les messages",
      already_texted: "un message a déjà été envoyé aujourd’hui",
      daily_limit: "la limite quotidienne a été atteinte",
      in_conversation: "il vous écrit déjà",
      no_channel: "aucun canal pour l’envoi",
      not_live: "l’assistant n’était pas en ligne",
      no_caller_number: "le numéro était masqué",
      too_late: "l’appel a été signalé trop tard",
    },
  },
};
