/** `roi.*` texts of the landing page's value calculator, in Spanish (a draft awaiting a native speaker's review). */

import type { Translation } from "../../../translate";
import type { roiEn } from "./roi.en";

export const roiEs: Translation<typeof roiEn> = {
  title: "¿Cuánto te cuestan las solicitudes que pierdes?",
  subtitle: "Cuenta solo lo que llega cuando nadie puede responder. Lo demás es aritmética simple, con tus números.",
  niche: "Tu tipo de negocio",
  missed: "Llamadas y mensajes que pierdes o respondes tarde, al mes",
  missedHint: "Una llamada que nadie contestó, un mensaje respondido horas después",
  afterHours: "De ellos, fuera del horario de trabajo",
  check: "Gasto promedio",
  checkHint: "Un gasto típico para este tipo de negocio; cámbialo por el tuyo",
  checkUnknown: "Aquí el gasto varía mucho: ingresa el tuyo",
  conversion: "Solicitudes que se convierten en reserva",
  plan: "Comparar con el plan",
  percent: "{value} %",
  resultLabel: "El asistente traería unos",
  bookings: {
    one: "{count} reserva más al mes",
    other: "{count} reservas más al mes",
  },
  bookingsUnderOne: "menos de una reserva más al mes",
  perMonth: "{value} al mes",
  multiple: "{multiple}× el precio de {plan} ({price} al mes)",
  belowPrice: "Menos que el precio de {plan} ({price} al mes): cuenta también el tiempo que tu equipo ahorra en responder.",
  breakEven: {
    one: "{count} reserva al mes paga el plan",
    other: "{count} reservas al mes pagan el plan",
  },
  noCheck: "Ingresa un gasto promedio para ver el dinero.",
  breakdown: {
    label: "Cómo se calcula",
    answered: "Respuestas fuera del horario de trabajo",
    bookings: "Reservas entre ellas",
    check: "Gasto promedio",
  },
  note: "Una estimación con tus números, no una promesa. En el panel ves las cifras reales: solicitudes respondidas, reservas y lo que dejaron.",
  currency: "en {currency}",
};
