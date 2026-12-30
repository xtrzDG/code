import { PageHeader } from "@/components/ui";
import { getI18n } from "@/i18n/server";

import { OutreachSkeleton } from "../_components/outreach/OutreachScreen";

export default async function AdminOutreachLoading() {
  const { t } = await getI18n();
  return (
    <>
      <PageHeader title={t("adminOutreach.title")} description={t("adminOutreach.description")} />
      <OutreachSkeleton />
    </>
  );
}
