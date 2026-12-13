import { pageMetadata } from "@/components/business/pageMetadata";
import { DocumentsScreen } from "./DocumentsScreen";

export const generateMetadata = pageMetadata("settings/documents");

export default async function DocumentsPage({ searchParams }: PageProps<"/b/[businessId]/settings/documents">) {
  return <DocumentsScreen showBooks={(await searchParams).view === "books"} />;
}
