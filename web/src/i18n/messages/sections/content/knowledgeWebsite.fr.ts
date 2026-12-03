/** `knowledgeWebsite.*` in French: importing from the website (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { knowledgeWebsiteEn } from "./knowledgeWebsite.en";

export const knowledgeWebsiteFr: Translation<typeof knowledgeWebsiteEn> = {
  website: {
    tabsLabel: "Que voulez-vous importer ?",
    tabMenu: "Menu ou grille tarifaire",
    tabWebsite: "Depuis votre site",
    title: "Importer depuis votre site",
    description:
      "Indiquez l’adresse de votre site. Nous lisons jusqu’à 15 de ses pages — menu, prix, prestations, questions et horaires d’ouverture — et vous montrons ce que nous avons trouvé avant tout changement.",
    address: "Adresse du site",
    addressHint: "Votre propre site, par exemple https://mon-bistrot.fr",
    start: "Lire mon site",
    starting: "Démarrage…",
    safety: "Seules les pages publiques sont lues. Rien ne parvient aux clients tant que vous n’avez pas vérifié et ajouté les éléments.",
    progressLabel: "Lecture de votre site",
    queued: "Démarrage dans un instant…",
    opening: "Ouverture de {host}…",
    reading: "Lecture de la page {current} sur {total}",
    found: { one: "{count} élément trouvé pour l’instant", other: "{count} éléments trouvés pour l’instant" },
    leaveHint: "Vous pouvez quitter cette page : l’import continue et ses résultats vous attendront ici.",
    doneTitle: { one: "{count} élément trouvé sur votre site", other: "{count} éléments trouvés sur votre site" },
    doneDescription: {
      one: "{count} page lue. Vérifiez les éléments avant leur ajout.",
      other: "{count} pages lues. Vérifiez les éléments avant leur ajout.",
    },
    review: "Vérifier les résultats",
    waitingTitle: "Des éléments de votre site vous attendent",
    waitingDescription: { one: "{count} élément trouvé sur {host}.", other: "{count} éléments trouvés sur {host}." },
    nothingTitle: "Rien à importer n’a été trouvé",
    nothingDescription:
      "Les pages ne contenaient ni menu, ni prix, ni prestations, ni questions, ni horaires d’ouverture lisibles. Essayez une autre adresse ou ajoutez les éléments à la main.",
    another: "Essayer une autre adresse",
    sourcePage: "Depuis {page}",
    errors: {
      required: "Saisissez l’adresse de votre site",
      address: "Saisissez une adresse web comme https://mon-bistrot.fr",
      failedTitle: "Le site n’a pas pu être lu",
      notPublic: "Ce n’est pas un site public. Utilisez l’adresse que les clients ouvrent dans leur navigateur.",
      notHttp: "Utilisez une adresse web commençant par http:// ou https://.",
      port: "Les adresses avec un port comme :8080 ne peuvent pas être lues. Utilisez l’adresse habituelle de votre site.",
      credentials: "Retirez le nom d’utilisateur et le mot de passe de l’adresse.",
      unknownHost: "Aucun site trouvé à cette adresse. Vérifiez l’orthographe.",
      timeout: "Le site a mis trop de temps à répondre. Réessayez dans quelques minutes.",
      unreachable: "Le site n’a pas pu être ouvert. Vérifiez l’adresse et que le site est en ligne.",
      httpStatus: "Le site a répondu avec l’erreur {status}. Vérifiez l’adresse.",
      unreadable: "L’adresse s’est ouverte, mais pas comme une page web lisible (un fichier, ou trop volumineux). Essayez l’adresse de votre page d’accueil.",
      reader: "Le service de lecture n’est pas disponible pour le moment. Réessayez plus tard.",
      interrupted: "L’import s’est arrêté avant la fin. Relancez-le.",
      running: "Votre site est déjà en cours de lecture. Attendez la fin de cet import.",
      tooMany: "Votre site a été importé 10 fois au cours de la dernière heure. Réessayez plus tard.",
    },
  },
};
