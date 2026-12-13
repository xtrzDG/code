"use client";

import { useRef, useState, type FormEvent } from "react";
import Link from "next/link";

import { isApiError } from "@/api/errors";
import { useNiche, useNiches } from "@/api/catalog";
import type { CurrentUserView } from "@/api/types";
import { CountrySelect } from "@/components/CountrySelect";
import { IconArrowRight } from "@/components/icons";
import { Alert, Button, ButtonLink, Field, Input, Select, useToast } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { formatMoney } from "@/lib/format";
import { businessPath, HOME_PATH, setupPath } from "@/lib/navigation";
import { offerKinds } from "@/lib/wizard/offers";
import { EMPTY_DRAFT } from "@/lib/tunnel/draft";

import { usePlace } from "../usePlace";
import { firstPrice, readFirstService, rememberFirstService, suggestedName, type FirstService } from "@/lib/tunnel/firstService";
import { FirstAnswerCall } from "./FirstAnswerCall";
import { saveFirstService } from "./saveFirstService";

export function FirstAnswer({ me, action }: { me: CurrentUserView; action: string | null }) {
  const { t, locale } = useI18n();
  const toast = useToast();
  const [saved, setSaved] = useState(() => readFirstService(me.user.id, action));
  const [service, setService] = useState(saved?.title ?? "");
  const [price, setPrice] = useState(saved?.price ?? "");
  const [niche, setNiche] = useState(saved?.niche ?? "");
  const [country, setCountry] = useState<string | null>(saved?.country ?? null);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  const [checked, setChecked] = useState(false);
  const running = useRef(false);
  const preview = useRef<HTMLElement>(null);
  const place = usePlace({ ...EMPTY_DRAFT, countryCode: country }, me.user.country_code);
  const niches = useNiches();
  const template = useNiche(niche);
  const kind = saved?.kind ?? (template.data?.niche.key === niche ? offerKinds(template.data.knowledge_kinds)[0] : undefined);
  const currency = saved?.currency ?? place.defaults?.profile.currency_code ?? "";
  const title = service.trim();
  const minor = currency ? firstPrice(price, currency) : null;
  const missingPrice = minor === null;
  const question = t("tunnelBusiness.first.question", { service: title });
  const remember = (value: FirstService) => {
    setSaved(value);
    rememberFirstService(me.user.id, value);
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setChecked(true);
    if (running.current || !title || !niche || !kind || missingPrice || !place.countryCode || !place.defaults || !place.timezone || !place.defaultLanguage) return;
    running.current = true;
    setBusy(true);
    setFailed(false);
    const draft: FirstService = saved ?? {
      action: crypto.randomUUID(), country: place.countryCode, currency, niche, kind, title, price,
      creation: {
        name: suggestedName(me.user.email, t("tunnelBusiness.first.temporaryName")),
        timezone: place.timezone, languages: place.languages, default_language: place.defaultLanguage,
      },
    };
    let checkpoint = draft;
    const checkpointSaved = (next: FirstService) => {
      checkpoint = next;
      remember(next);
    };
    remember(draft);
    window.history.replaceState(null, "", `?preview=${draft.action}`);
    try {
      const reply = await saveFirstService(draft, checkpointSaved, question);
      setFailed(!reply);
      if (reply) requestAnimationFrame(() => {
        preview.current?.focus({ preventScroll: true });
        window.scrollTo({ top: 0, behavior: "instant" });
      });
    } catch (error) {
      if (isApiError(error) && (error.status === 403 || error.status === 422) && !checkpoint.businessId) {
        // Creation was definitively refused. The owner may correct the form.
        rememberFirstService(me.user.id, null);
        setSaved(null);
      }
      toast.error(error, { access_denied: "tunnelBusiness.place.errors.restricted" });
      setFailed(true);
    } finally {
      setBusy(false);
      running.current = false;
    }
  };
  const locked = busy || Boolean(saved);
  const links = "inline-flex min-h-11 items-center text-sm font-medium text-ink underline";
  return (
    <main className="mx-auto w-full max-w-2xl space-y-6 px-4 py-6 sm:py-12">
      <header className="space-y-2">
        <h1 className="font-display text-3xl font-semibold tracking-tight text-ink sm:text-4xl">{t("tunnelBusiness.first.title")}</h1>
        {!saved?.reply ? <p className="text-ink-muted">{t("tunnelBusiness.first.description")}</p> : null}
      </header>
      {!saved?.reply ? (
        <form className="space-y-4 rounded-2xl border border-line bg-surface p-4 sm:p-6" noValidate onSubmit={(event) => void submit(event)}>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label={t("tunnelBusiness.business.kindTitle")} required error={checked && !niche ? t("validation.required") : undefined}>
              {(control) => (
                <Select {...control} className="[&>select]:min-h-11 [&>select]:text-base" value={niche} onChange={(event) => setNiche(event.target.value)} disabled={locked}>
                  <option value="">{t("tunnelBusiness.first.choose")}</option>
                  {niches.data?.niches.map((item) => <option key={item.key} value={item.key}>{item.name}</option>)}
                </Select>
              )}
            </Field>
            <Field label={t("tunnelBusiness.place.country")} required>
              {(control) => <CountrySelect {...control} className="[&>select]:min-h-11 [&>select]:text-base" countries={place.countryList} value={place.countryCode ?? ""} onValueChange={setCountry} disabled={locked} />}
            </Field>
          </div>
          <Field label={t("tunnelBusiness.first.service")} required error={checked && !title ? t("validation.required") : undefined}>
            {(control) => <Input {...control} className="min-h-11 text-base" value={service} onChange={(event) => setService(event.target.value)} disabled={locked} dir="auto" autoComplete="off" maxLength={160} />}
          </Field>
          <Field label={t("tunnelOffer.offer.price", { currency })} required error={checked && missingPrice ? t("tunnelBusiness.first.invalidPrice") : undefined}>
            {(control) => <Input {...control} className="min-h-11 text-base" value={price} onChange={(event) => setPrice(event.target.value)} disabled={locked} inputMode="decimal" autoComplete="off" />}
          </Field>
          {niches.error || template.error || place.profile.error || place.countries.error ? (
            <Alert tone="danger" title={t("tunnelBusiness.first.loadError")} action={<Button size="lg" variant="secondary" onClick={() => { niches.reload(); if (niche) template.reload(); place.profile.reload(); place.countries.reload(); }}>{t("common.retry")}</Button>} />
          ) : null}
          {failed ? <p role="alert" className="text-sm text-danger">{t("tunnelBusiness.first.retry")}</p> : null}
          <Button type="submit" size="lg" fullWidth isLoading={busy} loadingText={t("tunnelLaunch.try.typing")} disabled={!currency || !niches.data || (Boolean(niche) && !kind) || busy}>{t("tunnelBusiness.first.try")}</Button>
        </form>
      ) : (
        <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 rounded-xl border border-line bg-surface px-4 py-3">
          <span className="min-w-0 break-words font-medium text-ink"><bdi data-user-content>{saved.title}</bdi></span>
          <span className="text-sm text-ink-muted">{t("common.saved")}{minor !== null ? <> · <bdi>{formatMoney(minor, currency, locale)}</bdi></> : null}</span>
        </div>
      )}
      {saved ? (
        <section ref={preview} tabIndex={-1} aria-labelledby="first-preview" className="space-y-3 rounded-2xl border border-line bg-surface p-4 sm:p-6">
          <h2 id="first-preview" className="text-lg font-semibold text-ink">{t("tunnelLaunch.try.chatLabel")}</h2>
          <div role="log" aria-live="polite" aria-label={t("tunnelLaunch.try.chatLabel")} className="space-y-3 break-words">
            <p className="ms-auto w-fit max-w-[90%] rounded-2xl bg-accent-soft px-4 py-2 text-ink" dir="auto" data-user-content>{question}</p>
            {saved?.reply ? <p className="w-fit max-w-[92%] rounded-2xl bg-surface-muted px-4 py-2 text-ink" dir="auto" data-user-content>{saved.reply}</p> : null}
          </div>
          <div className="flex flex-wrap items-center gap-3">
            {saved.businessId && saved.itemId && saved.reply ? (
              <FirstAnswerCall businessId={saved.businessId} itemId={saved.itemId} action={saved.action} requested={Boolean(saved.callRequested)} onRequested={() => remember({ ...saved, callRequested: true })} />
            ) : null}
            {saved?.businessId && saved.reply ? (
              <ButtonLink size="lg" href={businessPath(saved.businessId) + "#setup-guide"} trailingIcon={<IconArrowRight className="size-4 rtl:-scale-x-100" />}>{t("tunnelBusiness.first.checklist")}</ButtonLink>
            ) : null}
          </div>
        </section>
      ) : null}
      <nav className="flex flex-wrap gap-x-5">
        <Link href={saved?.businessId ? setupPath(saved.businessId) : "/create?mode=full"} className={links}>
          {t("tunnelBusiness.first.full")}
        </Link>
        {me.memberships?.length ? <Link href={HOME_PATH} className={links}>{t("nav.allBusinesses")}</Link> : null}
      </nav>
    </main>
  );
}
