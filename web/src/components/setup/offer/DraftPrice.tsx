import { useId } from "react";
import type { Schema } from "@/api/types";
import { seasonDates } from "./seasonDates";
import { useI18n } from "@/i18n/client";
import { formatMoney } from "@/lib/format";
import type { TunnelOfferRow } from "@/lib/tunnel/offer";

function NightlyRates({ label, rates, currency, showCode }: {
  label: string; rates: Schema<"SeasonalNightlyRate">[]; currency: string; showCode: boolean;
}) {
  const { locale, t } = useI18n();
  const labelId = useId();
  const rateText = (minor: number) => {
    const formatted = formatMoney(minor, currency, locale);
    return showCode && !formatted.includes(currency) ? `${formatted} ${currency}` : formatted;
  };
  return <div>
    <p id={labelId} className="font-medium text-ink">{label}</p>
    {rates.length === 0 ? <p>{t("profileEdit.offer.noSeasonalRates")}</p> :
      <ul aria-labelledby={labelId} className="space-y-1">{rates.map((rate) =>
        <li key={rate.starts_on + rate.ends_on} className="flex flex-wrap items-baseline gap-x-2">
          {rate.name && <bdi className="min-w-0 max-w-full break-words">{rate.name}</bdi>}
          <span>{seasonDates(rate, locale)}</span>
          <bdi>{rateText(rate.nightly_rate_minor)}</bdi>
        </li>)}</ul>}
  </div>;
}

export function DraftPrice({ price }: { price: TunnelOfferRow["pendingPrice"] }) {
  const { t } = useI18n();
  if (!price || price.draft === price.customer && !price.seasons) return null;
  const showCode = price.seasons?.draftCurrency !== price.seasons?.customerCurrency;
  const empty = t("profileEdit.offer.compact.noPrice");
  return <div className="mt-1 space-y-2 text-sm text-ink-muted" role="status">
    {price.draft !== price.customer && <p>{t("profileEdit.offer.priceUntilPublish", { draft: price.draft ?? empty, customer: price.customer ?? empty })}</p>}
    {price.seasons && <>
      <NightlyRates label={t("profileEdit.offer.draftNightlyRates")} rates={price.seasons.draft} currency={price.seasons.draftCurrency} showCode={showCode} />
      <NightlyRates label={t("profileEdit.offer.currentNightlyRates")} rates={price.seasons.customer} currency={price.seasons.customerCurrency} showCode={showCode} />
    </>}
  </div>;
}
