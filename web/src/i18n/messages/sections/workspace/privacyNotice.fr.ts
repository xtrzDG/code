/** `privacyNotice.*`: the platform's default privacy notice for a business's chat, in French (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { privacyNoticeEn } from "./privacyNotice.en";

export const privacyNoticeFr: Translation<typeof privacyNoticeEn> = {
  title: "Politique de confidentialité",
  subtitle: "Comment {business} traite ce que vous écrivez dans son chat",
  whoTitle: "Qui répond",
  who: "{business} répond aux messages avec un assistant IA, sur son site web, sur cette page et dans les messageries. Assistant Workshop fournit l’assistant et traite vos messages pour le compte de {business}, qui décide de leur utilisation.",
  whatTitle: "Ce qui est conservé",
  whatMessages: "Ce que vous écrivez dans le chat et les réponses de l’assistant.",
  whatContacts: "Votre nom, votre numéro de téléphone ou votre e-mail, si vous les communiquez (par exemple pour une réservation ou pour être rappelé).",
  whatBrowser: "Une clé aléatoire dans le stockage de votre navigateur, pour que le chat reprenne là où vous l’avez laissé. Le chat ne dépose aucun cookie.",
  whatTechnical: "Des données techniques comme votre adresse IP, conservées peu de temps pour protéger le chat contre les abus.",
  whyTitle: "Pourquoi",
  why: "Pour répondre à vos questions, prendre les réservations et les demandes, et transmettre la conversation au personnel de {business} quand vous demandez à parler à une personne ou que l’assistant ne peut pas vous aider.",
  sharedTitle: "Qui y a accès",
  shared: "Le personnel de {business}. Pour rédiger les réponses, le texte de la conversation est traité par le fournisseur du modèle d’IA sur lequel fonctionne l’assistant, uniquement à cette fin.",
  keptTitle: "Combien de temps",
  kept:
    "{business} conserve les conversations pendant {conversations} après leur dernier message, et les journaux des traitements d’IA de l’assistant pendant {modelRecords} ; ils sont ensuite supprimés automatiquement. Vous pouvez à tout moment lui demander de supprimer les vôtres.",
  callsTitle: "Appels téléphoniques",
  callsRecorded: "Quand vous appelez {business}, son assistant IA répond. L’appel est enregistré et transcrit ; le personnel de {business} peut écouter l’enregistrement et lire la transcription.",
  callsNotRecorded:
    "Quand vous appelez {business}, son assistant IA répond. L’appel n’est pas enregistré ; ensuite, l’audio est supprimé et seule une transcription écrite est conservée, sans numéros de téléphone, adresses e-mail, ni numéros de carte ou de compte.",
  callsNotice: "Au début de l’appel, l’assistant indique que l’appel est enregistré.",
  callsConsent: "Au début de l’appel, l’assistant indique que l’appel est enregistré et que vous pouvez refuser l’enregistrement.",
  callsDecline: "Vous pouvez dire à tout moment que vous ne souhaitez pas que l’appel soit enregistré. L’appel continue ; ensuite, l’audio est supprimé et seule une transcription écrite est conservée, sans numéros de téléphone, adresses e-mail, ni numéros de carte ou de compte.",
  callsKept: "{business} conserve les enregistrements et transcriptions des appels pendant {recordings}, puis ils sont supprimés automatiquement.",
  rightsTitle: "Vos choix",
  rights: "Vous pouvez demander à {business} quelles données sont conservées à votre sujet, et les faire corriger ou supprimer : écrivez dans le chat ou contactez directement l’établissement. L’assistant peut se tromper : vérifiez les informations importantes (prix, horaires) auprès de l’établissement.",
  minorsTitle: "Enfants",
  minors:
    "Ce chat n’est pas destiné aux enfants de moins de 14 ans : un enfant de moins de 14 ans ne peut l’utiliser qu’avec le consentement d’un parent ou d’un tuteur (la loi italienne l’exige pour les services d’IA). Si vous avez moins de 14 ans, demandez à un parent ou à un tuteur d’écrire pour vous.",
  platformNote: "Ceci est la politique par défaut de la plateforme Assistant Workshop. {business} peut publier la sienne.",
  backToChat: "Retour au chat",
};
