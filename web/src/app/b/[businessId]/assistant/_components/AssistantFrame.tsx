"use client";

import { usePathname } from "next/navigation";
import { useMemo, useState, type ReactNode } from "react";

import { sectionQueries } from "@/api/sectionQueries";
import { useQuery } from "@/api/useQuery";
import { useApplyChanges } from "@/components/assistant/ApplyChangesContext";
import { useBusiness, useBusinessFormat } from "@/components/business/BusinessContext";
import { Button } from "@/components/ui";
import { SectionFrame } from "@/components/shell/SectionFrame";
import { useI18n } from "@/i18n/client";
import { liveVersion, sortVersions } from "@/lib/assistant/versions";

import { AssistantContext, type AssistantContextValue } from "./AssistantContext";
import { BuildVersionDialog } from "./BuildVersionDialog";

/**
 * The Assistant section: try it, what it knows, hours and rules, where it
 * answers and (under Advanced) versions and checks. Above the tabs whether
 * customers get answers, and for owners the publication status with
 * the changes customers do not get yet (components/assistant). Building a
 * version by hand stays under Advanced (the versions page).
 */
export function AssistantFrame({ children }: { children: ReactNode }) {
  const { t } = useI18n();
  const { business, isOwner } = useBusiness();
  const format = useBusinessFormat();
  const applyChanges = useApplyChanges();
  const path = usePathname();
  const isEditor = path.includes("/assistant/profile/");
  // Publication belongs to the editors, never to connection or chat controls.
  const publication = applyChanges.pending.data;
  const review = isOwner && publication?.is_live && publication.count === 0 && applyChanges.apply.phase !== "running"
    && path.endsWith("/assistant/knowledge");
  const [isBuilding, setBuilding] = useState(false);

  const versionsQuery = sectionQueries.assistantVersions(business.id);
  const versions = useQuery(versionsQuery.key, versionsQuery.fetch);
  const value = useMemo<AssistantContextValue>(() => ({ versions, openBuild: () => setBuilding(true) }), [versions]);

  const live = liveVersion(sortVersions(versions.data ?? []));

  return (
    <AssistantContext.Provider value={value}>
      <SectionFrame
        section="assistant"
        actions={
          review ? (
            <Button variant="ghost" onClick={applyChanges.open} aria-haspopup="dialog">
              {t("applyChanges.published")}
            </Button>
          ) : undefined
        }
        aside={
          versions.data && !isEditor ? (
            <p className="mb-3 flex items-start gap-2 text-xs text-ink-muted sm:text-sm" aria-live="polite">
              <span
                aria-hidden
                className={live ? "mt-1.5 size-2.5 shrink-0 animate-pulse rounded-full bg-success" : "mt-1.5 size-2.5 shrink-0 rounded-full bg-warning"}
              />
              <span>
                {live
                  ? live.published_at
                    ? t("applyChanges.status.liveSince", { date: format.dateTime(live.published_at) })
                    : t("applyChanges.status.live")
                  : t("applyChanges.status.notLive")}
              </span>
            </p>
          ) : null
        }
      >
        {children}
      </SectionFrame>
      {isBuilding ? (
        <BuildVersionDialog
          onClose={() => setBuilding(false)}
          // The new version reaches the list through the build's invalidation.
          onBuilt={() => setBuilding(false)}
        />
      ) : null}
    </AssistantContext.Provider>
  );
}
