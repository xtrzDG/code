"use client";

/**
 * The frame of a section with pages (Messages, Assistant, Settings): the
 * section's title, what it is for, its actions and the tabs of the pages
 * the viewer's role may open (badges where something waits; the
 * Assistant's advanced pages set apart at the end). The pages inside get
 * <h2> headers (SubPages). On a phone an open conversation takes the whole
 * screen, so the frame steps aside there.
 */

import { usePathname, useRouter } from "next/navigation";
import type { ReactNode } from "react";

import { useBusiness } from "@/components/business/BusinessContext";
import { SectionTabs, type SectionTab } from "@/components/content/SectionTabs";
import { IconWrench } from "@/components/icons";
import { OverflowMenu, PageHeader, SubPages, type PagePrimaryAction } from "@/components/ui";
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
  const router = useRouter();
  const pathname = usePathname();
  const location = businessLocation(pathname);
  const label = t(SECTION_LABELS[section]);
  const inEditor = pathname.includes("/assistant/profile/");
  const isConversationOpen = isConversationPath(pathname);

  if (location?.page === "settings/documents") return <>{children}</>;
  const pages = visiblePages(section, role);
  const more = pages.filter((entry) => entry.page !== location?.page && entry.isAdvanced);
  const visible = pages.filter((entry) => !more.includes(entry));
  const tabs: SectionTab[] = visible.map((entry) => ({
    href: businessPath(business.id, entry.page),
    isApart: entry.isAdvanced,
    label: (
      <>
        {entry.isAdvanced ? <IconWrench className="size-4" aria-hidden /> : null}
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
        ) : !inEditor && tabs.length > 1 ? (
          <div className="mb-5 flex min-w-0 items-center gap-2">
            <SectionTabs
              label={t("navigation.sectionPages", { section: label })}
              className="mb-0 min-w-0 flex-1"
              tabs={tabs}
              activeHref={location?.page ? businessPath(business.id, location.page) : undefined}
            />
            {more.length ? (
              <OverflowMenu
                placement="bottom"
                label={t("navigation.advanced")}
                actions={more.map(({ page, label }) => ({
                  key: page,
                  label: t(label),
                  onSelect: () => router.push(businessPath(business.id, page)),
                }))}
              />
            ) : null}
          </div>
        ) : null}
      </div>
      {isConversationOpen ? <h1 className="sr-only lg:hidden">{label}</h1> : null}
      <SubPages>{children}</SubPages>
    </>
  );
}
