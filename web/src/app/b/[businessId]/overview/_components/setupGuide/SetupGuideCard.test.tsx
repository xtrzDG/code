import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import type { CurrentUserView, Schema } from "@/api/types";
import { BusinessProvider } from "@/components/business/BusinessContext";
import { guideFixture } from "@/lib/setupGuide/fixtures";
import { renderInLocale } from "@/test/render";
import { business } from "../../../settings/_lib/settingsFixtures";
import { SetupGuideCard } from "./SetupGuideCard";

const me = { user: { id: "user_owner", is_platform_admin: false } } as unknown as CurrentUserView;
const next: Schema<"SetupStepView"> = {
  code: "business", status: "next", is_required: true, title: "Business profile",
  description: "Add business details", minutes: 2, missing: [], action: { target: "profile", label: "Fill in" },
};

it.each([false, true])("highlights one action and preserves the next step when live=%s", (isLive) => {
  const setup: Schema<"SetupView"> = {
    business_id: business.id, language: "en", steps: [next], next_action: next.action,
    percent: 70, minutes_left: 2, is_live: isLive, is_complete: false, can_go_live: false,
    apply: { business_id: business.id, is_in_progress: false, has_unapplied_changes: false },
    guide: guideFixture({}, { next_step: next.code }),
  };
  const { container } = renderInLocale(
    <BusinessProvider business={business} me={me}><SetupGuideCard setup={setup} isFinished={false} /></BusinessProvider>,
  );
  const fill = screen.getByRole("link", { name: "Fill in" });
  expect(fill.getAttribute("href")).toContain(business.id);
  const resume = screen.queryByRole("link", { name: "Continue setup" });
  if (isLive) expect(resume).toBeNull();
  else expect(resume?.getAttribute("href")).toContain("/setup");
  expect(Array.from(container.querySelectorAll("button.bg-accent-solid, a.bg-accent-solid"))).toEqual([isLive ? fill : resume]);
});
