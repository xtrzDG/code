"use client";

/**
 * The frame of a section with pages (Messages, Assistant, Settings): the
 * section's title, what it is for, its actions and the tabs of the pages
 * the viewer's role may open (badges where something waits; the
 * Assistant's advanced pages set apart at the end). The pages inside get
 * <h2> headers (SubPages). On a phone an open conversation takes the whole
 * screen, so the frame steps aside there.
 */

import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

import { useBusiness } from "@/components/business/BusinessContext";
import { SectionTabs, type SectionTab } from "@/components/content/SectionTabs";
import { IconWrench } from "@/components/icons";
import { PageHeader, SubPages, type PagePrimaryAction } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";
import { pageBadge } from "@/lib/inboxBadges";
import { businessLocation, businessPath, isConversationPath } from "@/lib/navigation";
import { SECTION_DESCRIPTIONS, SECTION_LABELS, visiblePages, type BusinessSection } from "@/lib/sections";

import { useAttentionCounts } from "./LiveEvents";
import { NavBadge } from "./NavBadge";
import { SettingsLinks } from "./SettingsLinks";
import { useMemberRole } from "./useMemberRole";

export function SectionFrame({
  section,
  actions,
  primaryAction,
  aside,
  children,
}: {
  section: BusinessSection;
  actions?: ReactNode;
  /** The section's main action (a floating button on phones, unless a page has its own). */
  primaryAction?: PagePrimaryAction;
  /** Under the title (the Assistant's live version). */
  aside?: ReactNode;
  children: ReactNode;
}) {
  const { t } = useI18n();
  const { business } = useBusiness();
  const role = useMemberRole();
  const counts = useAttentionCounts();
  const pathname = usePathname();
  const location = businessLocation(pathname);
  const label = t(SECTION_LABELS[section]);
  const isConversationOpen = isConversationPath(pathname);

  if (location?.page === "settings/documents") return <>{children}</>;
  const pages = visiblePages(section, role);
  // The advanced pages stand apart at the end: one is "Advanced", several go by their names.
  const advanced = pages.filter((entry) => entry.isAdvanced);
  const tabs: SectionTab[] = pages.map((entry) => ({
    href: businessPath(business.id, entry.page),
    isApart: entry === advanced[0],
    title: entry.isAdvanced && advanced.length === 1 ? t(entry.label) : undefined,
    label: entry.isAdvanced ? (
      <>
        {entry === advanced[0] ? <IconWrench className="size-4" aria-hidden /> : null}
        {advanced.length > 1 ? (
          <span>{t(entry.label)}</span>
        ) : (
          <>
            <span>{t("navigation.advanced")}</span>
            <span className="sr-only">: {t(entry.label)}</span>
          </>
        )}
      </>
    ) : (
      <>
        <span>{t(entry.label)}</span>
        <NavBadge count={pageBadge(entry.page, counts)} size="sm" />
      </>
    ),
  }));

  return (
    <>
      <div className={cn(isConversationOpen && "hidden lg:block")}>
        <PageHeader
          title={label}
          description={section === "settings" ? undefined : t(SECTION_DESCRIPTIONS[section])}
          actions={actions}
          primaryAction={primaryAction}
          tight
        />
        {aside}
        {section === "settings" && pages.length > 1 ? (
          <SettingsLinks key={pathname} businessId={business.id} current={location?.page} pages={pages} />
        ) : tabs.length > 1 ? (
          <SectionTabs
            label={t("navigation.sectionPages", { section: label })}
            tabs={tabs}
            activeHref={location?.page ? businessPath(business.id, location.page) : undefined}
          />
        ) : null}
      </div>
      {isConversationOpen ? <h1 className="sr-only lg:hidden">{label}</h1> : null}
      <SubPages>{children}</SubPages>
    </>
  );
}
