import { useState } from "react";
import { Button, Field, Input, Modal } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { formatMoney, majorToMinor, moneyInputProblem, parseDecimalInput } from "@/lib/format";
import type { TunnelOfferRow } from "@/lib/tunnel/offer";
import { seasonDates } from "./seasonDates";
import type { OfferRowPatch } from "./useOfferRows";

/** The API accepts newly entered prices only in the business currency. Never relabel old minor units. */
export function LegacyOfferPrice({ row, currency, onChange }: { row: TunnelOfferRow; currency: string; onChange: (patch: OfferRowPatch) => void }) {
  const { t, locale } = useI18n();
  const [amounts, setAmounts] = useState<string[] | null>(null);
  const original = row.sourcePrice!;
  const previous = original.currency_code!;
  const seasons = original.seasonal_rates ?? [];
  const label = t("profileEdit.offer.setCurrency", { currency });
  const fields = [
    { label: t("profileEdit.offer.basePrice"), original: original.price_minor },
    ...seasons.map((rate) => ({ label: [rate.name, seasonDates(rate, locale)].filter(Boolean).join(" · "), original: rate.nightly_rate_minor })),
  ];
  function valid(value: string, index: number) {
    if (!value.trim()) return index === 0 && original.price_minor == null && seasons.length > 0;
    if (moneyInputProblem(value, currency)) return false;
    const parsed = parseDecimalInput(value, currency);
    return parsed != null && Number.isSafeInteger(majorToMinor(parsed, currency));
  }
  const save = () => {
    if (!amounts || !amounts.every(valid)) return;
    const replacementRates = seasons.map((rate, i) => ({
      ...rate, nightly_rate_minor: majorToMinor(parseDecimalInput(amounts[i + 1]!, currency)!, currency),
    }));
    onChange({ price: amounts[0]!, replacementRates });
    setAmounts(null);
  };
  return <>
    <Button type="button" variant="ghost" size="sm" className="min-h-11" onClick={() => setAmounts(fields.map(() => ""))}>{label}</Button>
    <Modal open={amounts !== null} onClose={() => setAmounts(null)} title={label}>
      {amounts && <div className="space-y-4">
        <p className="text-sm text-ink-muted">{t("profileEdit.offer.newCurrencyHint", { currency, previous })}</p>
        {fields.map((field, i) => <Field key={i} label={field.label} hint={field.original == null ? undefined : formatMoney(field.original, previous, locale)}>{(attrs) =>
          <Input {...attrs} inputMode="decimal" dir="ltr" value={amounts[i] ?? ""}
            onKeyDown={(event) => { if (event.key === "Enter") event.stopPropagation(); }}
            onChange={(event) => setAmounts(amounts.map((value, index) => index === i ? event.target.value : value))} />}</Field>)}
        <div className="flex flex-wrap gap-2">
          <Button type="button" onClick={save} disabled={!amounts.every(valid)}>{t("common.save")}</Button>
          <Button type="button" variant="ghost" onClick={() => setAmounts(null)}>{t("common.cancel")}</Button>
        </div>
      </div>}
    </Modal>
  </>;
}
