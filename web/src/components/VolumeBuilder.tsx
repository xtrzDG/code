"use client";

import Link from "next/link";
import { useState } from "react";

import { Button, Input } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { numberFormat } from "@/lib/intl/formatters";
import { CREATE_PATH } from "@/lib/navigation";
import { legalPath } from "@/lib/publicSite/paths";
import { moneyLabel } from "@/lib/publicSite/prices";
import { volumeQuote, wholeQuantity, type Rules, type Selection } from "@/lib/publicSite/volumeQuote";

const DAYS = 30;

type Props = {
  rules: Rules | null;
  current?: Selection | null;
  onChoose?: (choice: Selection) => void;
  action?: string;
};

export function VolumeBuilder({ rules, current, action, onChoose }: Props) {
  const { t, locale } = useI18n();
  const [daily, setDaily] = useState(!current);
  const [calls, setCalls] = useState("5");
  const [duration, setDuration] = useState("3");
  const [chats, setChats] = useState("10");
  const [monthlyMinutes, setMinutes] = useState(String(current?.minutes ?? 450));
  const [monthlyChats, setDialogs] = useState(String(current?.dialogs ?? 300));
  const minutes = daily ? wholeQuantity(calls) * wholeQuantity(duration) * DAYS : wholeQuantity(monthlyMinutes);
  const dialogs = daily ? wholeQuantity(chats) * DAYS : wholeQuantity(monthlyChats);
  const valid = Number.isSafeInteger(minutes) && Number.isSafeInteger(dialogs)
    && minutes + dialogs > 0 && (!daily || wholeQuantity(duration) > 0);
  const same = !!current && minutes === current.minutes && dialogs === current.dialogs;
  const choice = same ? current : valid && rules ? volumeQuote(rules, minutes, dialogs) : null;
  const number = numberFormat(locale);
  function field(label: string, value: string, setValue: (next: string) => void) {
    return (
      <label className="flex min-w-0 flex-col justify-between gap-1 text-sm font-medium">
        {label}
        <Input className="h-11 tabular-nums" inputMode="numeric" value={value} maxLength={7}
          onChange={(event) => setValue(event.target.value)} />
      </label>
    );
  }
  const contact = (
    <Link className="inline-flex min-h-11 items-center font-semibold text-accent underline" href={legalPath(locale, "contact")}>
      {t("publicPricing.volume.contact")}
    </Link>
  );

  return (
    <details className="mt-4 rounded-2xl border border-line bg-surface px-5 text-ink">
      <summary className="min-h-11 cursor-pointer py-4 text-sm font-semibold focus-visible:outline-focus">
        {t("publicPricing.volume.title")}
      </summary>
      {!rules ? contact : (
        <div className="space-y-3 pb-5">
          <div className="flex flex-wrap items-center justify-between gap-x-3">
            <p className="text-sm text-ink-muted">
              {daily ? t("publicPricing.volume.daily") : t("publicPricing.volume.exact")}
            </p>
            <Button variant="ghost" className="min-h-11" onClick={() => {
              if (daily && valid) {
                setMinutes(String(minutes));
                setDialogs(String(dialogs));
              }
              setDaily(!daily);
            }}>
              {daily ? t("publicPricing.volume.direct") : t("publicPricing.volume.estimate")}
            </Button>
          </div>
          {daily ? (
            <div className="grid grid-cols-3 gap-3">
              {field(t("publicPricing.volume.calls"), calls, setCalls)}
              {field(t("publicPricing.volume.length"), duration, setDuration)}
              {field(t("publicPricing.volume.chats"), chats, setChats)}
            </div>
          ) : (
            <div className="grid grid-cols-2 gap-3">
              {field(t("publicPricing.volume.minutes"), monthlyMinutes, setMinutes)}
              {field(t("publicPricing.volume.dialogs"), monthlyChats, setDialogs)}
            </div>
          )}
          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-line pt-4">
            <div role="status" aria-atomic="true" className="space-y-1 text-sm text-ink-muted">
              {choice ? (
                <>
                  <p className="text-xl font-semibold tabular-nums text-ink">
                    {t("publicPricing.volume.amount", { price: moneyLabel(choice.expected_price, locale) })}
                  </p>
                  <p>{t("publicPricing.volume.included", {
                    minutes: number.format(minutes), dialogs: number.format(dialogs),
                    rate: moneyLabel({ amount_minor: choice.expected_overage_minor, currency_code: choice.expected_price.currency_code }, locale),
                  })}</p>
                </>
              ) : !valid ? t("publicPricing.volume.required") : t("publicPricing.volume.large")}
            </div>
            {choice ? (
              onChoose ? (
                <Button className="min-h-11" variant="secondary" disabled={same} onClick={() => onChoose(choice)}>
                  {same ? t("publicPricing.volume.current") : action}
                </Button>
              ) : (
                <a className="inline-flex min-h-11 items-center text-accent underline" href={CREATE_PATH}>
                  {t("publicPricing.volume.start")}
                </a>
              )
            ) : valid ? contact : null}
          </div>
        </div>
      )}
    </details>
  );
}
