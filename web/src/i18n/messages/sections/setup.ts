/**
 * Texts of "Create an AI assistant", the full-screen setup at /create and
 * /b/{id}/setup: its frame, the business and where it is, what it offers
 * and when it is open, who helps and where customers write, trying it,
 * the launch and the finale.
 *
 * Top-level keys are namespaces. They are spread into the dictionaries of
 * every locale, so they must not clash with the namespaces of the other
 * dictionaries (the frame's `setup.*` is the invitation before the
 * assistant exists, in shell.ts). The other languages are type-checked against `en`.
 */

import type { Translation } from "../../translate";
import { tunnelEn } from "./setup/tunnel.en";
import { tunnelBusinessEn } from "./setup/tunnelBusiness.en";
import { tunnelLaunchEn } from "./setup/tunnelLaunch.en";
import { tunnelOfferEn } from "./setup/tunnelOffer.en";
import { tunnelTeamEn } from "./setup/tunnelTeam.en";
import { tunnelIt } from "./setup/tunnel.it";
import { tunnelBusinessIt } from "./setup/tunnelBusiness.it";
import { tunnelLaunchIt } from "./setup/tunnelLaunch.it";
import { tunnelOfferIt } from "./setup/tunnelOffer.it";
import { tunnelTeamIt } from "./setup/tunnelTeam.it";
import { tunnelEs } from "./setup/tunnel.es";
import { tunnelBusinessEs } from "./setup/tunnelBusiness.es";
import { tunnelLaunchEs } from "./setup/tunnelLaunch.es";
import { tunnelOfferEs } from "./setup/tunnelOffer.es";
import { tunnelTeamEs } from "./setup/tunnelTeam.es";
import { tunnelRu } from "./setup/tunnel.ru";
import { tunnelBusinessRu } from "./setup/tunnelBusiness.ru";
import { tunnelLaunchRu } from "./setup/tunnelLaunch.ru";
import { tunnelOfferRu } from "./setup/tunnelOffer.ru";
import { tunnelTeamRu } from "./setup/tunnelTeam.ru";
import { tunnelFr } from "./setup/tunnel.fr";
import { tunnelBusinessFr } from "./setup/tunnelBusiness.fr";
import { tunnelLaunchFr } from "./setup/tunnelLaunch.fr";
import { tunnelOfferFr } from "./setup/tunnelOffer.fr";
import { tunnelTeamFr } from "./setup/tunnelTeam.fr";

export const setupFlowEn = {
  tunnel: tunnelEn,
  tunnelBusiness: tunnelBusinessEn,
  tunnelOffer: tunnelOfferEn,
  tunnelTeam: tunnelTeamEn,
  tunnelLaunch: tunnelLaunchEn,
} as const;

export const setupFlowIt: Translation<typeof setupFlowEn> = {
  tunnel: tunnelIt,
  tunnelBusiness: tunnelBusinessIt,
  tunnelOffer: tunnelOfferIt,
  tunnelTeam: tunnelTeamIt,
  tunnelLaunch: tunnelLaunchIt,
};

export const setupFlowEs: Translation<typeof setupFlowEn> = {
  tunnel: tunnelEs,
  tunnelBusiness: tunnelBusinessEs,
  tunnelOffer: tunnelOfferEs,
  tunnelTeam: tunnelTeamEs,
  tunnelLaunch: tunnelLaunchEs,
};

export const setupFlowRu: Translation<typeof setupFlowEn> = {
  tunnel: tunnelRu,
  tunnelBusiness: tunnelBusinessRu,
  tunnelOffer: tunnelOfferRu,
  tunnelTeam: tunnelTeamRu,
  tunnelLaunch: tunnelLaunchRu,
};

export const setupFlowFr: Translation<typeof setupFlowEn> = {
  tunnel: tunnelFr,
  tunnelBusiness: tunnelBusinessFr,
  tunnelOffer: tunnelOfferFr,
  tunnelTeam: tunnelTeamFr,
  tunnelLaunch: tunnelLaunchFr,
};
