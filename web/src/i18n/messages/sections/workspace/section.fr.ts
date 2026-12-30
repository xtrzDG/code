/**
 * The workspace section (`../workspace.ts`) in French: a draft awaiting native
 * review, composed here so the section file stays small.
 */

import type { Translation } from "../../../translate";
import type { workspaceEn } from "../workspace";
import { adminFr } from "./admin.fr";
import { adminActionsFr } from "./adminActions.fr";
import { adminChurnFr } from "./adminChurn.fr";
import { adminIncidentFr } from "./adminIncident.fr";
import { adminMetricsFr } from "./adminMetrics.fr";
import { adminOutreachFr } from "./adminOutreach.fr";
import { adminReplyGuardFr } from "./adminReplyGuard.fr";
import { adminReplySpeedFr } from "./adminReplySpeed.fr";
import { adminSecurityFr } from "./adminSecurity.fr";
import { adminSpendFr } from "./adminSpend.fr";
import { adminStoryFr } from "./adminStory.fr";
import { adminSystemFr } from "./adminSystem.fr";
import { adminSystemFoldsFr } from "./adminSystemFolds.fr";
import { adminTeamFr } from "./adminTeam.fr";
import { billingFr } from "./billing.fr";
import { billingCardFr } from "./billingCard.fr";
import { billingLifecycleFr } from "./billingLifecycle.fr";
import { apiIntegrationsFr } from "./apiIntegrations.fr";
import { calendarSyncFr } from "./calendarSync.fr";
import { callSettingsFr } from "./callSettings.fr";
import { channelPagesFr } from "./channelPages.fr";
import { channelSetupFr } from "./channelSetup.fr";
import { channelsFr } from "./channels.fr";
import { workspaceCommonFr } from "./common.fr";
import { assistantControlsFr } from "./assistantControls.fr";
import { customerMemoryFr } from "./customerMemory.fr";
import { dataExportsFr } from "./dataExports.fr";
import { dataTasksFr } from "./dataTasks.fr";
import { providerCircuitsFr } from "./providerCircuits.fr";
import { platformBrakesFr } from "./platformBrakes.fr";
import { formFieldsFr } from "./formFields.fr";
import { loginOptionsFr } from "./loginOptions.fr";
import { metaConnectFr } from "./metaConnect.fr";
import { notificationsFr } from "./notifications.fr";
import { phoneNumbersFr } from "./phoneNumbers.fr";
import { privacyNoticeFr } from "./privacyNotice.fr";
import { privacyRetentionFr } from "./privacyRetention.fr";
import { qualityFr } from "./quality.fr";
import { quickRepliesFr } from "./quickReplies.fr";
import { reviewSettingsFr } from "./reviewSettings.fr";
import { settingsFr } from "./settings.fr";
import { settingsRecordsFr } from "./settingsRecords.fr";
import { shareFr } from "./share.fr";
import { widgetSitesFr } from "./widgetSites.fr";

export const workspaceFr: Translation<typeof workspaceEn> = {
  workspace: workspaceCommonFr,
  channels: channelsFr,
  channelPages: channelPagesFr,
  channelSetup: channelSetupFr,
  metaConnect: metaConnectFr,
  loginOptions: loginOptionsFr,
  billing: billingFr,
  billingLifecycle: billingLifecycleFr,
  billingCard: billingCardFr,
  settings: { ...settingsFr, ...settingsRecordsFr },
  notifications: notificationsFr,
  callSettings: callSettingsFr,
  phoneNumbers: phoneNumbersFr,
  reviewSettings: reviewSettingsFr,
  calendarSync: calendarSyncFr,
  apiIntegrations: apiIntegrationsFr,
  quickReplies: quickRepliesFr,
  admin: adminFr,
  adminSecurity: adminSecurityFr,
  adminActions: adminActionsFr,
  adminMetrics: adminMetricsFr,
  adminOutreach: adminOutreachFr,
  adminChurn: adminChurnFr,
  adminStory: adminStoryFr,
  adminReplySpeed: adminReplySpeedFr,
  adminReplyGuard: adminReplyGuardFr,
  adminSystem: { ...adminSystemFr, folds: adminSystemFoldsFr },
  adminTeam: adminTeamFr,
  adminIncident: adminIncidentFr,
  share: shareFr,
  privacyNotice: privacyNoticeFr,
  dataExports: dataExportsFr,
  quality: qualityFr,
  customerMemory: customerMemoryFr,
  assistantControls: assistantControlsFr,
  privacyRetention: privacyRetentionFr,
  widgetSites: widgetSitesFr,
  adminSpend: adminSpendFr,
  dataTasks: dataTasksFr,
  providerCircuits: providerCircuitsFr,
  platformBrakes: platformBrakesFr,
  formFields: formFieldsFr,
};
