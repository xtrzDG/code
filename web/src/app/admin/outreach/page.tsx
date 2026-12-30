import type { Metadata } from "next";

import { getI18n } from "@/i18n/server";

import { OutreachScreen } from "../_components/outreach/OutreachScreen";

export async function generateMetadata(): Promise<Metadata> {
  const { t } = await getI18n();
  return { title: t("adminOutreach.title") };
}

/** The founder's outreach (GET /v1/admin/outreach): campaign visits, new owners, payments. */
export default function AdminOutreachPage() {
  return <OutreachScreen />;
}
