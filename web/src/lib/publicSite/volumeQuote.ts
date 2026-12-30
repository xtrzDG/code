import type { Schema } from "@/api/types";

export type Rules = Schema<"VolumeRules">;
export type Selection = Schema<"VolumeChoice">;

/** Same integer coefficients as the server. It validates the displayed price before any mutation. */
export function volumeQuote(rules: Rules, minutes: number, dialogs: number): Selection | null {
  if (![minutes, dialogs].every((value) => Number.isSafeInteger(value) && value >= 0)
    || minutes > rules.max_minutes || dialogs > rules.max_dialogs || minutes + dialogs === 0) {
    return null;
  }
  const units = rules.monthly_units + rules.minute_units * minutes + rules.dialog_units * dialogs;
  const unit = rules.units_per_usd;
  if (!Number.isSafeInteger(units + 11 * unit) || unit <= 0) return null;
  const dollars = Math.max(rules.minimum_usd, 10 * Math.floor((units + 11 * unit - 1) / (10 * unit)) - 1);
  let amount = dollars * rules.minor_per_usd;
  for (const floor of rules.floors) {
    if (minutes >= floor.minutes && dialogs >= floor.dialogs) amount = Math.max(amount, floor.amount_minor);
  }
  return {
    minutes,
    dialogs,
    expected_price: { amount_minor: amount, currency_code: rules.currency_code },
    expected_overage_minor: rules.overage_minor,
  };
}

/** A blank field is not an instruction to buy a zero allowance. */
export function wholeQuantity(text: string): number {
  return /^\d+$/.test(text) ? Number(text) : Number.NaN;
}
