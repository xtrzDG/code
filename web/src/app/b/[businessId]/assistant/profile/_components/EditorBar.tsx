"use client";

/**
 * The footer of a section editor shows whether
 * the changes are saved ("Saving…", "Saved", or what went wrong), and the way back.
 */

import Link from "next/link";

import { IconAlert, IconArrowLeft, IconCheck } from "@/components/icons";
import { useApplyChanges } from "@/components/assistant/ApplyChangesContext";
import type { SaveState } from "@/components/setup/TunnelHeader";
import { ActionBar, Button, Spinner } from "@/components/ui";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";
import { profilePath } from "@/lib/profile/sections";

function SaveStatus({ state }: { state: SaveState }) {
  const { t } = useI18n();
  return (
    <p
      role="status"
      data-save-state={state}
      className={cn(
        "inline-flex min-h-8 items-center gap-1.5 rounded-full px-3 text-xs font-medium",
        state === "failed" ? "bg-warning-soft text-warning" : "bg-surface-muted/80 text-ink-muted",
      )}
    >
      {state === "saving" ? <Spinner size="sm" /> : state === "saved" ? <IconCheck className="size-3.5 text-success" aria-hidden /> : state === "failed" ? <IconAlert className="size-3.5" aria-hidden /> : null}
      {t(`profileEdit.status.${state}`)}
    </p>
  );
}

export function EditorBar({ businessId, state }: { businessId: string; state: SaveState }) {
  const { t } = useI18n();
  const { canApply, apply, open, pending } = useApplyChanges();
  return (
    <ActionBar
      className="sticky bottom-[calc(4rem+env(safe-area-inset-bottom))] z-10 rounded-xl border shadow-sm lg:bottom-3"
      result={<SaveStatus state={state} />}
    >
      <Link href={profilePath(businessId)} className="inline-flex min-h-11 min-w-11 items-center justify-center gap-1 text-ink-muted hover:text-ink">
        <IconArrowLeft className="size-4 rtl:-scale-x-100" aria-hidden />
        <span className="max-sm:sr-only">{t("profileEdit.back")}</span>
      </Link>
      {canApply && pending.data && !pending.data.is_live ? (
        <Button onClick={open} aria-haspopup="dialog" disabled={state === "saving" || state === "failed" || apply.phase === "running"}>
          {t("applyChanges.sheet.apply")}
        </Button>
      ) : null}
    </ActionBar>
  );
}
