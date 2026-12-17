/**
 * The workspace section (`../workspace.ts`) in Russian: a draft awaiting native
 * review, composed here so the section file stays small.
 */

import type { Translation } from "../../../translate";
import type { workspaceEn } from "../workspace";
import { adminRu } from "./admin.ru";
import { adminActionsRu } from "./adminActions.ru";
import { adminChurnRu } from "./adminChurn.ru";
import { adminIncidentRu } from "./adminIncident.ru";
import { adminMetricsRu } from "./adminMetrics.ru";
import { adminOutreachRu } from "./adminOutreach.ru";
import { adminReplyGuardRu } from "./adminReplyGuard.ru";
import { adminReplySpeedRu } from "./adminReplySpeed.ru";
import { adminSecurityRu } from "./adminSecurity.ru";
import { adminSpendRu } from "./adminSpend.ru";
import { adminStoryRu } from "./adminStory.ru";
import { adminSystemRu } from "./adminSystem.ru";
import { adminSystemFoldsRu } from "./adminSystemFolds.ru";
import { adminTeamRu } from "./adminTeam.ru";
import { billingRu } from "./billing.ru";
import { billingCardRu } from "./billingCard.ru";
import { billingLifecycleRu } from "./billingLifecycle.ru";
import { apiIntegrationsRu } from "./apiIntegrations.ru";
import { calendarSyncRu } from "./calendarSync.ru";
import { callSettingsRu } from "./callSettings.ru";
import { channelPagesRu } from "./channelPages.ru";
import { channelSetupRu } from "./channelSetup.ru";
import { channelsRu } from "./channels.ru";
import { workspaceCommonRu } from "./common.ru";
import { assistantControlsRu } from "./assistantControls.ru";
import { customerMemoryRu } from "./customerMemory.ru";
import { dataExportsRu } from "./dataExports.ru";
import { dataTasksRu } from "./dataTasks.ru";
import { providerCircuitsRu } from "./providerCircuits.ru";
import { platformBrakesRu } from "./platformBrakes.ru";
import { formFieldsRu } from "./formFields.ru";
import { loginOptionsRu } from "./loginOptions.ru";
import { metaConnectRu } from "./metaConnect.ru";
import { notificationsRu } from "./notifications.ru";
import { phoneNumbersRu } from "./phoneNumbers.ru";
import { privacyNoticeRu } from "./privacyNotice.ru";
import { privacyRetentionRu } from "./privacyRetention.ru";
import { qualityRu } from "./quality.ru";
import { quickRepliesRu } from "./quickReplies.ru";
import { reviewSettingsRu } from "./reviewSettings.ru";
import { settingsRu } from "./settings.ru";
import { settingsRecordsRu } from "./settingsRecords.ru";
import { shareRu } from "./share.ru";
import { widgetSitesRu } from "./widgetSites.ru";

export const workspaceRu: Translation<typeof workspaceEn> = {
  workspace: workspaceCommonRu,
  channels: channelsRu,
  channelPages: channelPagesRu,
  channelSetup: channelSetupRu,
  metaConnect: metaConnectRu,
  loginOptions: loginOptionsRu,
  billing: billingRu,
  billingLifecycle: billingLifecycleRu,
  billingCard: billingCardRu,
  settings: { ...settingsRu, ...settingsRecordsRu },
  notifications: notificationsRu,
  callSettings: callSettingsRu,
  phoneNumbers: phoneNumbersRu,
  reviewSettings: reviewSettingsRu,
  calendarSync: calendarSyncRu,
  apiIntegrations: apiIntegrationsRu,
  quickReplies: quickRepliesRu,
  admin: adminRu,
  adminSecurity: adminSecurityRu,
  adminActions: adminActionsRu,
  adminMetrics: adminMetricsRu,
  adminOutreach: adminOutreachRu,
  adminChurn: adminChurnRu,
  adminStory: adminStoryRu,
  adminReplySpeed: adminReplySpeedRu,
  adminReplyGuard: adminReplyGuardRu,
  adminSystem: { ...adminSystemRu, folds: adminSystemFoldsRu },
  adminTeam: adminTeamRu,
  adminIncident: adminIncidentRu,
  share: shareRu,
  privacyNotice: privacyNoticeRu,
  dataExports: dataExportsRu,
  quality: qualityRu,
  customerMemory: customerMemoryRu,
  assistantControls: assistantControlsRu,
  privacyRetention: privacyRetentionRu,
  widgetSites: widgetSitesRu,
  adminSpend: adminSpendRu,
  dataTasks: dataTasksRu,
  providerCircuits: providerCircuitsRu,
  platformBrakes: platformBrakesRu,
  formFields: formFieldsRu,
};
