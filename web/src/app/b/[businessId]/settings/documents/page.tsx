import { pageMetadata } from "@/components/business/pageMetadata";
import { DocumentsScreen } from "./DocumentsScreen";

export const generateMetadata = pageMetadata("settings/documents");

export default function DocumentsPage() {
  return <DocumentsScreen />;
}
