import { api } from "@/api/client";
import { unwrap } from "@/api/result";
import { fileNameFromDisposition, saveFile } from "../billing/_lib/billingDetails";

export async function downloadOriginal(business_id: string, document_id: string) {
  const request = api.GET("/v1/businesses/{business_id}/documents/{document_id}/original", {
    params: { path: { business_id, document_id } }, parseAs: "blob",
  });
  const blob = await unwrap<Blob>(request);
  saveFile(blob, fileNameFromDisposition((await request).response.headers.get("content-disposition"), document_id));
}

export async function exportDocuments(business_id: string, type: "csv" | "zip", month: string | null) {
  const params = { path: { business_id }, query: { month: month ?? undefined } };
  const blob = await unwrap<Blob>(type === "csv"
    ? api.GET("/v1/businesses/{business_id}/documents/exports/csv", { params, parseAs: "blob" })
    : api.GET("/v1/businesses/{business_id}/documents/exports/zip", { params, parseAs: "blob" }));
  saveFile(blob, month ? `documents-${month}.${type}` : `documents.${type}`);
}
