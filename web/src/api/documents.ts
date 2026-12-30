"use client";

import { api } from "./client";
import { queryKeys } from "./queryKeys";
import { useQuery } from "./useQuery";

export function useDocumentsAvailability(id: string, enabled: boolean) {
  return useQuery(queryKeys.documents.availability(id), () =>
    api.GET("/v1/businesses/{business_id}/documents/availability", { params: { path: { business_id: id } } }), { enabled });
}
