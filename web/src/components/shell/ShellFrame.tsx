"use client";

/**
 * Page frame of the signed-in cabinet. Large screens: the sidebar
 * (collapsible to icons) and the page. Phones: a calm top bar, the page and
 * the bottom tab bar with "More". The navigation is passed in by
 * BusinessShell (business pages) or AdminShell (platform admin). On phones
 * the page's header folds into the top bar and its primary action floats
 * above the tab bar (PhoneChromeProvider, components/ui/PhoneChrome).
 * The page's "?" opens its help article in a drawer (components/help), and
 * the platform team's announcements show above every page. Cmd/Ctrl+K (or
 * the search button of the phone's bar) opens the command palette: the
 * pages of the navigation and, in a business, its customers,
 * conversations and bookings (components/CommandPalette).
 */

import { startTransition, useMemo, useState, type ReactNode } from "react";

import type { CurrentUserView } from "@/api/types";
import { CommandPaletteProvider } from "@/components/CommandPaletteProvider";
import type { PaletteSearchScope } from "@/components/CommandPaletteSearch";
import { PageDetails } from "./PhonePageInfo";
import { AnnouncementBanner } from "@/components/help/AnnouncementBanner";
import { HelpLink } from "@/components/help/HelpLink";
import { HelpProvider } from "@/components/help/HelpProvider";
import { PageHelpProvider, PhoneChromeProvider, usePhoneChromeSnapshot } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";
import { afterNextPaint } from "@/lib/afterNextPaint";
import { sidebarCookie } from "@/lib/shellPreferences";

import { MoreSheet } from "./MoreSheet";
import { PhoneTabBar } from "./PhoneTabBar";
import { PhoneTopBar } from "./PhoneTopBar";
import { ServiceWorker } from "./ServiceWorker";
import { Sidebar } from "./Sidebar";
import type { ShellNavItem } from "./types";
import { UserAvatar } from "./UserAvatar";

/** The page; on phones it leaves room for the tab bar and, when there is one, the floating button. */
function ShellMain({ isWide, showTabBar, children }: { isWide: boolean; showTabBar: boolean; children: ReactNode }) {
  const { fab } = usePhoneChromeSnapshot();
  return (
    <main
      id="main"
      tabIndex={-1}
      className={cn(
        "mx-auto w-full px-4 py-6 focus:outline-none sm:px-6 lg:px-8 lg:py-8",
        isWide ? "max-w-[100rem]" : "max-w-6xl",
        showTabBar && (fab ? "pb-[calc(10.5rem+env(safe-area-inset-bottom))]" : "pb-[calc(6.5rem+env(safe-area-inset-bottom))]"),
        showTabBar && "lg:pb-8",
      )}
    >
      {children}
    </main>
  );
}

export function ShellFrame({
  items,
  switcher,
  sidebarReplacement,
  title,
  context,
  me,
  initialCollapsed,
  showTabBar = true,
  showPhoneTopBar = true,
  isWide = false,
  ring,
  helpSlug = null,
  searchScope = null,
  children,
}: {
  items: readonly ShellNavItem[];
  /** The business switcher, in the sidebar and in "More" (closes "More" once used). */
  switcher?: (onNavigate?: () => void, compact?: boolean) => ReactNode;
  /** Instead of the sections in the sidebar (the setup entry), for the expanded or collapsed sidebar. */
  sidebarReplacement?: (collapsed: boolean) => ReactNode;
  /** Where you are, for the phone's top bar. */
  title?: string;
  /** The business name (user content) or "Platform admin", above the title on phones. */
  context?: ReactNode;
  me: CurrentUserView;
  initialCollapsed: boolean;
  /** False before the assistant exists and on an open conversation (its reply box needs the space). */
  showTabBar?: boolean;
  /**
   * False on an open conversation: its own bar (back, customer, actions) is the top of the phone
   * screen. The top bar still keeps its room, hidden under that bar (it yields), so opening and
   * closing a conversation never moves the page.
   */
  showPhoneTopBar?: boolean;
  /** The page uses the full width of large screens (the inbox: a list beside a conversation). */
  isWide?: boolean;
  /** The setup guide's progress: under the switcher, and in the phone's bar (compact). */
  ring?: (compact: boolean) => ReactNode;
  /** The help article of the page that is open (the "?" beside its title). */
  helpSlug?: string | null;
  /** The business the palette searches (customers, conversations, bookings); null: pages only. */
  searchScope?: PaletteSearchScope | null;
  children: ReactNode;
}) {
  const { t } = useI18n();
  const [collapsed, setCollapsed] = useState(initialCollapsed);
  const [isMoreOpen, setMoreOpen] = useState(false);
  // "More" opens and closes after the tap has painted, in a transition (not useTransition, whose
  // pending flag would redraw the shell at once): the sheet's commit never holds the tap's frame.
  const showMore = (open: boolean) => afterNextPaint(() => startTransition(() => setMoreOpen(open)));
  // One element per help article: a new one on every redraw of the shell would redraw every page that reads it.
  const pageHelp = useMemo(() => (helpSlug ? <HelpLink slug={helpSlug} /> : null), [helpSlug]);
  const tabItems = items.filter((item) => item.inTabBar);
  // Settings and Accountant own their local navigation. Keep all destinations in the palette.
  const menuItems = items.map((item) =>
    item.key === "settings" || item.key === "accountant" ? { ...item, pages: undefined } : item,
  );
  const moreItems = menuItems.filter((item) => !item.inTabBar);

  const toggleCollapsed = () => {
    const next = !collapsed;
    setCollapsed(next);
    document.cookie = sidebarCookie(next ? "collapsed" : "expanded");
  };

  return (
    <CommandPaletteProvider links={items.filter((item) => !item.secondary)} searchScope={searchScope}>
    <PageHelpProvider help={pageHelp}>
    <PhoneChromeProvider hasTopBar={showPhoneTopBar} hasFabSlot={showTabBar}>
    <HelpProvider pageSlug={helpSlug} details={<PageDetails />}>
    <div
      data-shell-frame=""
      data-collapsed={collapsed || undefined}
      className="min-h-dvh [--sidebar-width:16rem] data-collapsed:[--sidebar-width:4.5rem]"
    >
      <ServiceWorker />
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:start-3 focus:z-50 focus:rounded-lg focus:border focus:border-line focus:bg-surface focus:px-4 focus:py-2"
      >
        {t("nav.skipToContent")}
      </a>

      <aside
        data-collapsed={collapsed || undefined}
        className="fixed inset-y-0 start-0 z-20 hidden w-(--sidebar-width) border-e border-line bg-canvas transition-[width] duration-(--motion-base) ease-(--ease-emphasized) lg:block"
      >
        <Sidebar
          items={menuItems}
          top={
            switcher || ring ? (
              <>
                {switcher?.(undefined, collapsed)}
                {ring?.(collapsed)}
              </>
            ) : undefined
          }
          replacement={sidebarReplacement}
          me={me}
          collapsed={collapsed}
          onToggleCollapsed={toggleCollapsed}
        />
      </aside>

      <div className="transition-[padding] duration-(--motion-base) ease-(--ease-emphasized) lg:ps-(--sidebar-width)">
        <PhoneTopBar
          title={title}
          context={context}
          ring={ring?.(true)}
          yields={!showPhoneTopBar}
          action={
            showTabBar ? undefined : (
              <button
                type="button"
                onClick={() => showMore(true)}
                aria-label={t("account.menu")}
                aria-haspopup="dialog"
                aria-expanded={isMoreOpen}
                className="flex size-11 cursor-pointer items-center justify-center rounded-full"
              >
                <UserAvatar user={me.user} />
              </button>
            )
          }
        />
        <AnnouncementBanner />
        <ShellMain isWide={isWide} showTabBar={showTabBar}>
          {children}
        </ShellMain>
      </div>

      {showTabBar ? (
        <PhoneTabBar
          items={tabItems}
          isMoreActive={moreItems.some((item) => item.isActive)}
          isMoreOpen={isMoreOpen}
          onOpenMore={() => showMore(true)}
        />
      ) : null}
      <MoreSheet
        open={isMoreOpen}
        onClose={() => showMore(false)}
        items={showTabBar ? moreItems : []}
        top={switcher ? (onNavigate) => switcher(onNavigate) : undefined}
        me={me}
      />
    </div>
    </HelpProvider>
    </PhoneChromeProvider>
    </PageHelpProvider>
    </CommandPaletteProvider>
  );
}
