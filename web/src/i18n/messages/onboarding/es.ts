import type { Translation } from "../../translate";
import type { onboardingEn } from "./en";
import { profileEditEs } from "./profileEdit.es";

/** Texts of the business profile in Spanish (draft awaiting a native speaker's review). Keys as in en.ts. */
export const onboardingEs: Translation<typeof onboardingEn> = {
  onboarding: {
    choose: "Elige…",
    gaps: {
      times: { one: "{count} vez", other: "{count} veces" },
      notReady: { one: "Falta {count} dato obligatorio", other: "Faltan {count} datos obligatorios" },
    },
    week: {
      closed: "Cerrado",
      opens: "Abre",
      closes: "Cierra",
      addInterval: "Agregar un descanso o un segundo turno",
      removeInterval: "Quitar el intervalo",
      overnight: "hasta las {time} del día siguiente",
      roundTheClock: "Abierto las 24 horas",
      copyToAll: "Copiar el lunes a todos los días",
    },
    offer: {
      kinds: {
        faq: "Pregunta y respuesta",
        policy: "Regla",
        menu_item: "Plato del menú",
        service: "Servicio",
        room_type: "Tipo de habitación",
        package: "Paquete",
        vehicle: "Vehículo",
        product: "Producto",
      },
    },
    booking: {
      noBookings: "Tu sector no recibe reservas: el asistente reúne las solicitudes y se las pasa al responsable.",
      resourceKinds: {
        table: "Mesa",
        room: "Habitación",
        staff: "Profesional",
        arena: "Cancha o sala",
        bay: "Puesto de servicio",
        vehicle: "Vehículo",
        slot: "Franja horaria",
      },
    },
    resources: {
      namePlaceholder: "Por ejemplo: Cancha 1",
    },
  },
  profileEdit: profileEditEs,
};
