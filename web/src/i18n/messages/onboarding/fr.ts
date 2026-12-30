import type { Translation } from "../../translate";
import type { onboardingEn } from "./en";
import { profileEditFr } from "./profileEdit.fr";

/** Texts of the business profile in French (a draft awaiting a native speaker's review). Keys as in en.ts. */
export const onboardingFr: Translation<typeof onboardingEn> = {
  onboarding: {
    choose: "Choisir…",
    gaps: {
      times: { one: "{count} fois", other: "{count} fois" },
      notReady: { one: "Il manque {count} élément obligatoire", other: "Il manque {count} éléments obligatoires" },
    },
    week: {
      closed: "Fermé",
      opens: "Ouverture",
      closes: "Fermeture",
      addInterval: "Ajouter une pause ou un second service",
      removeInterval: "Supprimer la plage",
      overnight: "jusqu’à {time} le lendemain",
      roundTheClock: "Ouvert 24 h/24",
      copyToAll: "Copier le lundi sur tous les jours",
    },
    offer: {
      kinds: {
        faq: "Question et réponse",
        policy: "Règle",
        menu_item: "Plat du menu",
        service: "Prestation",
        room_type: "Type de chambre",
        package: "Formule",
        vehicle: "Véhicule",
        product: "Produit",
      },
    },
    booking: {
      noBookings: "Votre secteur ne prend pas de réservations : l’assistant recueille les demandes et les transmet au responsable.",
      resourceKinds: {
        table: "Table",
        room: "Chambre",
        staff: "Professionnel",
        arena: "Terrain ou salle",
        bay: "Poste d’atelier",
        vehicle: "Véhicule",
        slot: "Créneau horaire",
      },
    },
    resources: {
      namePlaceholder: "Par exemple : Salle 1",
    },
  },
  profileEdit: profileEditFr,
};
