/**
 * The workspace section (`../workspace.ts`) in Spanish: a draft awaiting native
 * review, composed here so the section file stays small.
 */

import type { Translation } from "../../../translate";
import type { workspaceEn } from "../workspace";
import { adminEs } from "./admin.es";
import { adminActionsEs } from "./adminActions.es";
import { adminChurnEs } from "./adminChurn.es";
import { adminIncidentEs } from "./adminIncident.es";
import { adminMetricsEs } from "./adminMetrics.es";
import { adminOutreachEs } from "./adminOutreach.es";
import { adminReplyGuardEs } from "./adminReplyGuard.es";
import { adminReplySpeedEs } from "./adminReplySpeed.es";
import { adminSecurityEs } from "./adminSecurity.es";
import { adminSpendEs } from "./adminSpend.es";
import { adminStoryEs } from "./adminStory.es";
import { adminSystemEs } from "./adminSystem.es";
import { adminSystemFoldsEs } from "./adminSystemFolds.es";
import { adminTeamEs } from "./adminTeam.es";
import { billingEs } from "./billing.es";
import { billingCardEs } from "./billingCard.es";
import { billingLifecycleEs } from "./billingLifecycle.es";
import { apiIntegrationsEs } from "./apiIntegrations.es";
import { calendarSyncEs } from "./calendarSync.es";
import { callSettingsEs } from "./callSettings.es";
import { channelPagesEs } from "./channelPages.es";
import { channelSetupEs } from "./channelSetup.es";
import { channelsEs } from "./channels.es";
import { workspaceCommonEs } from "./common.es";
import { assistantControlsEs } from "./assistantControls.es";
import { customerMemoryEs } from "./customerMemory.es";
import { dataExportsEs } from "./dataExports.es";
import { dataTasksEs } from "./dataTasks.es";
import { providerCircuitsEs } from "./providerCircuits.es";
import { platformBrakesEs } from "./platformBrakes.es";
import { formFieldsEs } from "./formFields.es";
import { loginOptionsEs } from "./loginOptions.es";
import { metaConnectEs } from "./metaConnect.es";
import { notificationsEs } from "./notifications.es";
import { phoneNumbersEs } from "./phoneNumbers.es";
import { privacyNoticeEs } from "./privacyNotice.es";
import { privacyRetentionEs } from "./privacyRetention.es";
import { qualityEs } from "./quality.es";
import { quickRepliesEs } from "./quickReplies.es";
import { reviewSettingsEs } from "./reviewSettings.es";
import { settingsEs } from "./settings.es";
import { settingsRecordsEs } from "./settingsRecords.es";
import { shareEs } from "./share.es";
import { widgetSitesEs } from "./widgetSites.es";

export const workspaceEs: Translation<typeof workspaceEn> = {
  workspace: workspaceCommonEs,
  channels: channelsEs,
  channelPages: channelPagesEs,
  channelSetup: channelSetupEs,
  metaConnect: metaConnectEs,
  loginOptions: loginOptionsEs,
  billing: billingEs,
  billingLifecycle: billingLifecycleEs,
  billingCard: billingCardEs,
  settings: { ...settingsEs, ...settingsRecordsEs },
  notifications: notificationsEs,
  callSettings: callSettingsEs,
  phoneNumbers: phoneNumbersEs,
  reviewSettings: reviewSettingsEs,
  calendarSync: calendarSyncEs,
  apiIntegrations: apiIntegrationsEs,
  quickReplies: quickRepliesEs,
  admin: adminEs,
  adminSecurity: adminSecurityEs,
  adminActions: adminActionsEs,
  adminMetrics: adminMetricsEs,
  adminOutreach: adminOutreachEs,
  adminChurn: adminChurnEs,
  adminStory: adminStoryEs,
  adminReplySpeed: adminReplySpeedEs,
  adminReplyGuard: adminReplyGuardEs,
  adminSystem: { ...adminSystemEs, folds: adminSystemFoldsEs },
  adminTeam: adminTeamEs,
  adminIncident: adminIncidentEs,
  share: shareEs,
  privacyNotice: privacyNoticeEs,
  dataExports: dataExportsEs,
  quality: qualityEs,
  customerMemory: customerMemoryEs,
  assistantControls: assistantControlsEs,
  privacyRetention: privacyRetentionEs,
  widgetSites: widgetSitesEs,
  adminSpend: adminSpendEs,
  dataTasks: dataTasksEs,
  providerCircuits: providerCircuitsEs,
  platformBrakes: platformBrakesEs,
  formFields: formFieldsEs,
};
