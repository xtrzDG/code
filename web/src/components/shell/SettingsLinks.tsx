"use client";

import Link from "next/link";
import { useId, useState } from "react";

import { IconChevronRight } from "@/components/icons";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";
import { businessPath, type BusinessPage } from "@/lib/navigation";
import type { PageEntry } from "@/lib/sections";

/** One list shared by phone and desktop. Keep a deep-linked page visible when the rest close. */
export function SettingsLinks({
  businessId,
  current,
  pages,
}: {
  businessId: string;
  current?: BusinessPage | null;
  pages: readonly PageEntry[];
}) {
  const { t } = useI18n();
  const [expanded, setExpanded] = useState(false);
  const id = useId();
  const primary = pages.filter((entry) => !entry.isAdvanced || entry.page === current);
  const other = pages.filter((entry) => entry.isAdvanced && entry.page !== current);
  const link = (entry: PageEntry) => (
    <Link
      key={entry.page}
      href={businessPath(businessId, entry.page)}
      aria-current={entry.page === current ? "page" : undefined}
      className={cn(
        "inline-flex min-h-11 items-center rounded-xl px-3 text-sm font-medium focus-visible:outline-focus",
        entry.page === current ? "bg-accent-soft text-accent-ink" : "text-ink-muted hover:bg-surface-muted hover:text-ink",
      )}
    >
      {t(entry.label)}
    </Link>
  );
  return (
    <nav aria-label={t("navigation.sectionPages", { section: t("navigation.sections.settings") })} className="border-b border-line pb-3">
      <div className="flex flex-wrap items-center gap-1">
        {primary.map(link)}
        {other.length > 0 ? (
          <button
            type="button"
            aria-expanded={expanded}
            aria-controls={id}
            onClick={() => setExpanded(!expanded)}
            className="inline-flex min-h-11 items-center gap-2 rounded-xl px-3 text-sm font-medium text-ink hover:bg-surface-muted focus-visible:outline-focus"
          >
            {t("navigation.moreSettings")}
            <IconChevronRight aria-hidden className={cn("size-4", expanded ? "rotate-90" : "rtl:rotate-180")} />
          </button>
        ) : null}
      </div>
      <div id={id} hidden={!expanded}>
        <div className="mt-2 grid grid-cols-1 gap-1 rounded-2xl border border-line bg-surface p-2 min-[360px]:grid-cols-2 lg:grid-cols-4">
          {other.map(link)}
        </div>
      </div>
    </nav>
  );
}
