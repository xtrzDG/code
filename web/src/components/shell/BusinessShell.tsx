"use client";

/**
 * The frame of /b/[businessId]/*. Once the assistant exists: six sections
 * (Overview, Inbox, Bookings, Customers, Assistant, Settings), the ones the
 * viewer's role opens, with badges where something waits; the open
 * section's pages under it in the sidebar; on owner phones Bookings, Messages,
 * Services, Schedule and More. The
 * inbox (a list beside a conversation) uses the full width; an open
 * conversation takes the whole phone screen, its own bar on top. Before
 * that: one big "Create an AI assistant" entry, and every page shows the
 * invitation to create it. The setup flow itself (/b/{id}/setup) is full
 * screen, without the frame. Over the pages, owners see the changes their
 * customers do not get yet, with "Apply changes" (components/assistant),
 * and the setup guide's progress ring until the guide is finished; the
 * first customers and bookings are celebrated with a toast (components/
 * setupGuide). While platform support looks into the cabinet, a banner
 * over the pages says who, why and until when (components/shell/
 * SupportBanner). The "?" beside a page's title opens its help article,
 * and the Inbox, the Assistant and Channels show a tip once (components/
 * help).
 */

import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";
import type { ComponentType, ReactNode } from "react";

import { useDocumentsAvailability } from "@/api/documents";
import { useI18n } from "@/i18n/client";
import { helpSlugForPage } from "@/lib/help/helpTopics";
import { sectionBadge, pageBadge } from "@/lib/inboxBadges";
import { ADMIN_PATH, businessLocation, businessPath, isConversationPath, type BusinessPage } from "@/lib/navigation";
import { profileSectionPath } from "@/lib/profile/sections";
import { SECTION_LABELS, SECTION_TAB_LABELS, canOpenPage, pageLabel, sectionOf, visiblePages, visibleSections, type BusinessSection } from "@/lib/sections";

import { ApplyChangesProvider } from "../assistant/ApplyChangesContext";
import { CoachMarkSlot } from "../help/CoachMark";
import { MilestoneCelebrations } from "../setupGuide/MilestoneCelebrations";
import { SetupRing } from "../setupGuide/SetupRing";
import { PendingChangesBanner } from "../assistant/PendingChangesBanner";
import { BusinessSwitcher } from "../BusinessSwitcher";
import { UserContent } from "../ui";
import { useBusiness } from "../business/BusinessContext";
import { IconClipboard, IconCalendar, IconClock, IconTag, IconGauge, IconInbox, IconSettings, IconShield, IconSparkles, IconUsers, type IconProps } from "../icons";
import { LiveEventsProvider, useAttentionCounts } from "./LiveEvents";
import { OwnersOnlyPage } from "./OwnersOnlyPage";
import { SetupEntry } from "./setup/SetupEntry";
import { SetupHero } from "./setup/SetupHero";
import { ShellFrame } from "./ShellFrame";
import { ClosureBanner } from "./ClosureBanner";
import { DpaBanner } from "./DpaBanner";
import { SecurityNudgeBanner } from "./SecurityNudgeBanner";
import { SupportBanner } from "./SupportBanner";
import type { ShellNavItem } from "./types";
import { useMemberRole } from "./useMemberRole";

const SECTION_ICONS: Record<BusinessSection, ComponentType<IconProps>> = {
  overview: IconGauge,
  inbox: IconInbox,
  bookings: IconCalendar,
  customers: IconUsers,
  assistant: IconSparkles,
  settings: IconSettings,
};

/** Customers and Settings live under "More" on phones; the other four sections are the tab bar. */
const MORE_SECTIONS: ReadonlySet<BusinessSection> = new Set(["customers", "settings"]);

export type PagePrefetch = Partial<Record<BusinessPage, () => void>>;

function useNavItems(prefetch: PagePrefetch): ShellNavItem[] {
  const { t } = useI18n();
  const { business, isPlatformAdmin } = useBusiness();
  const role = useMemberRole();
  const counts = useAttentionCounts();
  const pathname = usePathname();
  const current = businessLocation(pathname)?.page ?? null;
  const shortcuts: ShellNavItem[] = role === "owner" ? (["offer", "hours"] as const).map((section) => {
    const href = profileSectionPath(business.id, section);
    return {
      key: section, href,
      icon: section === "offer" ? IconTag : IconClock,
      label: t(`profileEdit.sections.${section}.title`),
      isActive: pathname === href,
      inTabBar: true,
    };
  }) : [];
  const onShortcut = shortcuts.some((item) => item.isActive);

  const documents = useDocumentsAvailability(business.id, role === "owner");
  const inBooks = useSearchParams().get("view") === "books";
  const inAccountant = current === "settings/documents";
  const items: ShellNavItem[] = visibleSections(role).map((section) => {
    const pages = visiblePages(section, role);
    const home = pages[0]?.page ?? section;
    return {
      key: section,
      href: businessPath(business.id, home),
      label: t(SECTION_LABELS[section]),
      icon: SECTION_ICONS[section],
      isActive: !onShortcut && !inAccountant && current !== null && sectionOf(current) === section,
      badge: sectionBadge(
        pages.map((entry) => entry.page),
        counts,
      ),
      onPrefetch: prefetch[home],
      inTabBar: role === "owner" ? section === "inbox" || section === "bookings" : !MORE_SECTIONS.has(section),
      tabLabel: t(SECTION_TAB_LABELS[section] ?? SECTION_LABELS[section]),
      pages: pages.map((entry) => ({
        href: businessPath(business.id, entry.page),
        label: t(entry.label),
        isActive: !inAccountant && current === entry.page,
        badge: pageBadge(entry.page, counts),
        isAdvanced: entry.isAdvanced,
        onPrefetch: prefetch[entry.page],
      })),
    };
  });
  items.splice(items.findIndex((item) => item.key === "assistant"), 0, ...shortcuts);
  if (documents.data?.enabled && role === "owner") {
    const documentsHref = businessPath(business.id, "settings/documents");
    const booksHref = documentsHref + "?view=books";
    items.splice(items.findIndex((item) => item.key === "settings"), 0, {
      key: "accountant",
      href: booksHref,
      label: t("books.accountant"),
      icon: IconClipboard,
      isActive: inAccountant,
      pages: [
        { href: booksHref, label: t("books.title"), isActive: inAccountant && inBooks },
        { href: documentsHref, label: t("documents.title"), isActive: inAccountant && !inBooks },
      ],
    });
  }
  if (isPlatformAdmin) {
    items.push({ key: "admin", href: ADMIN_PATH, label: t("nav.admin"), icon: IconShield, isActive: false, secondary: true });
  }
  return items;
}

function CabinetFrame({ children, prefetch, initialCollapsed }: { children: ReactNode; prefetch: PagePrefetch; initialCollapsed: boolean }) {
  const { t } = useI18n();
  const { business, me } = useBusiness();
  const role = useMemberRole();
  const pathname = usePathname();
  const page = businessLocation(pathname)?.page ?? null;
  const items = useNavItems(prefetch);

  return (
    <ShellFrame
      items={items}
      me={me}
      initialCollapsed={initialCollapsed}
      context={<UserContent>{business.name}</UserContent>}
      title={items.find((item) => item.isActive && !item.pages)?.label ?? (page ? t(pageLabel(page)) : undefined)}
      showTabBar={!isConversationPath(pathname)}
      showPhoneTopBar={!isConversationPath(pathname)}
      isWide={page === "inbox"}
      ring={(compact) => <SetupRing compact={compact} />}
      helpSlug={helpSlugForPage(page)}
      searchScope={{ businessId: business.id, timeZone: business.timezone }}
      switcher={(onNavigate, compact) => (
        <BusinessSwitcher
          memberships={me.memberships ?? []}
          currentBusinessId={business.id}
          currentBusinessName={business.name}
          onNavigate={onNavigate}
          compact={compact}
        />
      )}
    >
      {page && !canOpenPage(page, role) ? (
        <OwnersOnlyPage />
      ) : (
        <>
          {/* Changes customers do not get yet; an open conversation keeps the whole phone screen. */}
          {isConversationPath(pathname) ? null : <PendingChangesBanner />}
          {/* Platform support looking in: always shown, the owner must see it. */}
          <SupportBanner />
          {/* A closing business counts down to its deletion (the whole team sees it). */}
          {isConversationPath(pathname) ? null : <ClosureBanner />}
          {/* A new data processing agreement to accept (owners). */}
          {isConversationPath(pathname) ? null : <DpaBanner />}
          {/* After go-live: the owner's reminder to turn on a second factor. Not over the inbox, a work
              surface: on a phone the list under it would jump up as a conversation opens. */}
          {page === "inbox" ? null : <SecurityNudgeBanner />}
          {isConversationPath(pathname) ? null : <CoachMarkSlot page={page} />}
          {children}
          <MilestoneCelebrations />
        </>
      )}
    </ShellFrame>
  );
}

function SetupFrame({ initialCollapsed, children }: { initialCollapsed: boolean; children: ReactNode }) {
  const { t } = useI18n();
  const { business, me, isOwner, isPlatformAdmin } = useBusiness();
  const canSetUp = isOwner || isPlatformAdmin;
  const documents = useDocumentsAvailability(business.id, canSetUp);
  const viewingBooks = businessLocation(usePathname())?.page === "settings/documents";

  return (
    <ShellFrame
      items={[]}
      me={me}
      initialCollapsed={initialCollapsed}
      context={<UserContent>{business.name}</UserContent>}
      title={t(viewingBooks && canSetUp && documents.data?.enabled ? "books.accountant" : "setup.navEntry")}
      showTabBar={false}
      sidebarReplacement={(collapsed) => <SetupEntry canSetUp={canSetUp} collapsed={collapsed} />}
      switcher={(onNavigate, compact) => (
        <BusinessSwitcher
          memberships={me.memberships ?? []}
          currentBusinessId={business.id}
          currentBusinessName={business.name}
          onNavigate={onNavigate}
          compact={compact}
        />
      )}
    >
      <SupportBanner />
      {viewingBooks && canSetUp && documents.data?.enabled ? children : <>
        <SetupHero canSetUp={canSetUp} />
        {documents.data?.enabled && canSetUp ? <Link className="inline-flex min-h-11 items-center gap-2 text-accent underline"
          href={businessPath(business.id, "settings/documents") + "?view=books"}><IconClipboard className="size-4" aria-hidden />{t("books.accountant")}</Link> : null}
      </>}
    </ShellFrame>
  );
}

/**
 * `prefetch` loads a page's first data while its link is under the pointer
 * or focused, so the page opens with it.
 */
export function BusinessShell({
  children,
  prefetch = {},
  initialCollapsed = false,
}: {
  children: ReactNode;
  prefetch?: PagePrefetch;
  /** The sidebar is a rail of icons (the person's choice, from a cookie). */
  initialCollapsed?: boolean;
}) {
  const { isSetUp } = useBusiness();
  // "Create an AI assistant" is full screen, before and after the launch.
  const isTunnel = businessLocation(usePathname())?.isSetup ?? false;
  return (
    <LiveEventsProvider enabled={isSetUp}>
      {isTunnel ? (
        children
      ) : isSetUp ? (
        <ApplyChangesProvider>
          <CabinetFrame prefetch={prefetch} initialCollapsed={initialCollapsed}>
            {children}
          </CabinetFrame>
        </ApplyChangesProvider>
      ) : (
        <SetupFrame initialCollapsed={initialCollapsed}>{children}</SetupFrame>
      )}
    </LiveEventsProvider>
  );
}
