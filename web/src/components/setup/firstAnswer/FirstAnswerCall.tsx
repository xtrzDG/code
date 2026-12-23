"use client";

import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useMutation } from "@/api/useMutation";
import { useQuery } from "@/api/useQuery";
import { Button } from "@/components/ui";
import { useI18n } from "@/i18n/client";

interface Props {
  businessId: string;
  itemId: string;
  action: string;
  requested: boolean;
  onRequested: () => void;
}

export function FirstAnswerCall({ businessId, itemId, action, requested, onRequested }: Props) {
  const { t } = useI18n();
  const endpoint = "/v1/businesses/{business_id}/setup/first-call/{item_id}";
  const params = { path: { business_id: businessId, item_id: itemId } };
  const eligibility = useQuery(queryKeys.setup.firstCall(businessId, itemId), () => api.GET(endpoint, { params }));
  const call = useMutation(() => api.POST(endpoint, { params, headers: { "Idempotency-Key": action + "-call" } }));

  if (requested) return <p role="status" className="text-sm text-ink-muted">{t("tunnelBusiness.first.calling")}</p>;
  if (!eligibility.data?.is_available) return null;
  return (
    <Button size="lg" variant="secondary" isLoading={call.isPending} onClick={async () => {
      const result = await call.run();
      if (result.ok && result.data.is_requested) onRequested();
    }}>
      {t("tunnelBusiness.first.call")}
    </Button>
  );
}
