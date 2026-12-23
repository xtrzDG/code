"use client";

import { api } from "@/api/client";
import { queryKeys } from "@/api/queryKeys";
import { useQuery } from "@/api/useQuery";

/** The founder's outreach page: campaign visits, new owners and payments of the last 30 days. */
export function useAdminOutreach() {
  return useQuery(queryKeys.admin.outreach(), () => api.GET("/v1/admin/outreach"));
}
