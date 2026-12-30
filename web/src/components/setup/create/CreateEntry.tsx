"use client";

import type { CurrentUserView } from "@/api/types";
import { LoadingRegion, SkeletonText } from "@/components/ui";
import { useIsClient } from "@/components/workspace/useIsClient";
import { useI18n } from "@/i18n/client";
import { browserStorage, readDraft } from "@/lib/tunnel/draft";

import { FirstAnswer } from "../firstAnswer/FirstAnswer";
import { CreateTunnel } from "./CreateTunnel";

export function CreateEntry({ me, preview }: { me: CurrentUserView; preview: string | null }) {
  const ready = useIsClient();
  const { t } = useI18n();
  if (!ready) return <LoadingRegion label={t("common.loading")} className="mx-auto w-full max-w-2xl p-6"><SkeletonText lines={4} /></LoadingRegion>;
  if (!preview && readDraft(browserStorage(), me.user.id)) return <CreateTunnel me={me} />;
  return <FirstAnswer me={me} action={preview} />;
}
