"use client";

import { useState } from "react";

import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useMutation } from "@/api/useMutation";
import { useQuery } from "@/api/useQuery";

/** First publication requires the owner to agree to this exact DPA version. */
export function useLaunchAgreement(businessId: string, enabled = true) {
  const dpa = useQuery(queryKeys.settings.dpa(businessId), () =>
    api.GET("/v1/businesses/{business_id}/dpa", { params: { path: { business_id: businessId } } }),
    { enabled },
  );
  const [isAgreed, setAgreed] = useState(false);
  const [showAgreementError, setShowAgreementError] = useState(false);
  const acceptDpa = useMutation(() => api.POST("/v1/businesses/{business_id}/dpa", { params: { path: { business_id: businessId } } }), {
    stale: [queryKeys.assistant.all(businessId)],
  });

  const isAccepted = dpa.data?.is_current_version_accepted ?? false;

  const confirm = async () => {
    if (!dpa.data) return false;
    if (!isAccepted) {
      if (!isAgreed) {
        setShowAgreementError(true);
        return false;
      }
      const accepted = await acceptDpa.run();
      if (!accepted.ok) {
        return false;
      }
      dpa.setData(accepted.data);
    }
    return true;
  };

  return {
    isLoading: dpa.isLoading && !dpa.data,
    isAccepted,
    version: dpa.data?.current_document_version ?? "",
    hasText: Boolean(dpa.data?.document_url),
    isAgreed,
    setAgreed: (agreed: boolean) => {
      setAgreed(agreed);
      setShowAgreementError(false);
    },
    showError: showAgreementError && !isAgreed,
    error: dpa.error,
    retry: dpa.reload,
    isAccepting: acceptDpa.isPending,
    confirm,
  };
}
