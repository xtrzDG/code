/**
 * Texts of two-factor sign-in: the second step of signing in and the
 * "confirm it is you" dialog (`mfa`), Account → Security and a business's
 * requirement for its team (`security`), the signed-in devices
 * (`devices`), platform support's access to a cabinet (`supportAccess`) and
 * the terms a person accepts by signing in (`legalConsent`), and the
 * audit log's tamper check (`auditChain`) with the platform admin's Audit
 * page (`adminAudit`), a client team's sign-ins on the admin's client page
 * (`adminSessions`), passkeys (`passkeys`) and the owner's reminder to
 * turn on a second factor (`securityNudge`).
 *
 * Top-level keys are namespaces, spread into the dictionaries of every
 * locale; the other languages are type-checked against `en`. Each namespace lives in its own
 * file per language under `./security/`.
 */

import type { Translation } from "../../translate";
import { adminAuditIt } from "./security/adminAudit.it";
import { adminAuditEn } from "./security/adminAudit.en";
import { adminSessionsEn } from "./security/adminSessions.en";
import { adminSessionsIt } from "./security/adminSessions.it";
import { auditChainIt } from "./security/auditChain.it";
import { auditChainEn } from "./security/auditChain.en";
import { devicesEn } from "./security/devices.en";
import { legalConsentEn } from "./security/legalConsent.en";
import { mfaEn } from "./security/mfa.en";
import { securityEn } from "./security/security.en";
import { supportAccessEn } from "./security/supportAccess.en";
import { devicesIt } from "./security/devices.it";
import { legalConsentIt } from "./security/legalConsent.it";
import { mfaIt } from "./security/mfa.it";
import { securityIt } from "./security/security.it";
import { supportAccessIt } from "./security/supportAccess.it";
import { passkeysEn } from "./security/passkeys.en";
import { passkeysIt } from "./security/passkeys.it";
import { securityNudgeEn } from "./security/securityNudge.en";
import { securityNudgeIt } from "./security/securityNudge.it";
import { adminAuditEs } from "./security/adminAudit.es";
import { adminSessionsEs } from "./security/adminSessions.es";
import { auditChainEs } from "./security/auditChain.es";
import { devicesEs } from "./security/devices.es";
import { legalConsentEs } from "./security/legalConsent.es";
import { mfaEs } from "./security/mfa.es";
import { securityEs } from "./security/security.es";
import { supportAccessEs } from "./security/supportAccess.es";
import { passkeysEs } from "./security/passkeys.es";
import { securityNudgeEs } from "./security/securityNudge.es";
import { adminAuditRu } from "./security/adminAudit.ru";
import { adminSessionsRu } from "./security/adminSessions.ru";
import { auditChainRu } from "./security/auditChain.ru";
import { devicesRu } from "./security/devices.ru";
import { legalConsentRu } from "./security/legalConsent.ru";
import { mfaRu } from "./security/mfa.ru";
import { securityRu } from "./security/security.ru";
import { supportAccessRu } from "./security/supportAccess.ru";
import { passkeysRu } from "./security/passkeys.ru";
import { securityNudgeRu } from "./security/securityNudge.ru";
import { adminAuditFr } from "./security/adminAudit.fr";
import { adminSessionsFr } from "./security/adminSessions.fr";
import { auditChainFr } from "./security/auditChain.fr";
import { devicesFr } from "./security/devices.fr";
import { legalConsentFr } from "./security/legalConsent.fr";
import { mfaFr } from "./security/mfa.fr";
import { securityFr } from "./security/security.fr";
import { supportAccessFr } from "./security/supportAccess.fr";
import { passkeysFr } from "./security/passkeys.fr";
import { securityNudgeFr } from "./security/securityNudge.fr";

export const securityFlowEn = {
  mfa: mfaEn,
  security: securityEn,
  devices: devicesEn,
  supportAccess: supportAccessEn,
  legalConsent: legalConsentEn,
  auditChain: auditChainEn,
  adminAudit: adminAuditEn,
  adminSessions: adminSessionsEn,
  passkeys: passkeysEn,
  securityNudge: securityNudgeEn,
} as const;

export const securityFlowIt: Translation<typeof securityFlowEn> = {
  mfa: mfaIt,
  security: securityIt,
  devices: devicesIt,
  supportAccess: supportAccessIt,
  legalConsent: legalConsentIt,
  auditChain: auditChainIt,
  adminAudit: adminAuditIt,
  adminSessions: adminSessionsIt,
  passkeys: passkeysIt,
  securityNudge: securityNudgeIt,
};

export const securityFlowEs: Translation<typeof securityFlowEn> = {
  mfa: mfaEs,
  security: securityEs,
  devices: devicesEs,
  supportAccess: supportAccessEs,
  legalConsent: legalConsentEs,
  auditChain: auditChainEs,
  adminAudit: adminAuditEs,
  adminSessions: adminSessionsEs,
  passkeys: passkeysEs,
  securityNudge: securityNudgeEs,
};

export const securityFlowRu: Translation<typeof securityFlowEn> = {
  mfa: mfaRu,
  security: securityRu,
  devices: devicesRu,
  supportAccess: supportAccessRu,
  legalConsent: legalConsentRu,
  auditChain: auditChainRu,
  adminAudit: adminAuditRu,
  adminSessions: adminSessionsRu,
  passkeys: passkeysRu,
  securityNudge: securityNudgeRu,
};

export const securityFlowFr: Translation<typeof securityFlowEn> = {
  mfa: mfaFr,
  security: securityFr,
  devices: devicesFr,
  supportAccess: supportAccessFr,
  legalConsent: legalConsentFr,
  auditChain: auditChainFr,
  adminAudit: adminAuditFr,
  adminSessions: adminSessionsFr,
  passkeys: passkeysFr,
  securityNudge: securityNudgeFr,
};
