/**
 * `adminOutreach.*` texts of the platform admin's Outreach page
 * (/admin/outreach), in English: the reference that it is typed against.
 */

export const adminOutreachEn = {
  nav: "Outreach",
  title: "Outreach",
  description:
    "Who opens the site from your links (?ref= and utm_*), who signs up and who pays: the last 30 days, times in UTC. Counted without cookies; addresses are never kept.",
  stripe: {
    live: "Stripe takes real payments (live mode).",
    test: "Stripe is in test mode: no real money is taken.",
    not_configured: "Stripe is not configured.",
  },
  referrals: {
    title: "Visits by link code",
    description: "Visits of the public site by links with a ref code or a campaign, most visited first.",
    empty: "No visits from a campaign link in the last 30 days.",
    code: "Ref code",
    noCode: "utm only",
    last7: "7 days",
    last30: "30 days",
    lastVisit: "Last visit",
    countries: "Countries",
  },
  visits: {
    title: "Latest visits",
    description: "The 50 newest visits from campaign links.",
    empty: "No visits yet.",
    time: "Time",
    page: "Page",
    code: "Ref code",
    campaign: "Source / medium / campaign",
    from: "Came from",
    country: "Country",
    browser: "Browser",
  },
  signups: {
    title: "New owners",
    description: "Accounts created in the last 30 days, newest first, with the link they came by.",
    empty: "No new owners in the last 30 days.",
    date: "Signed up",
    contact: "E-mail or phone",
    businesses: "Businesses",
    noBusiness: "none yet",
    code: "Ref code",
    campaign: "Source / campaign",
  },
  payments: {
    title: "Payments",
    description: "Invoices paid in the last 30 days, newest first.",
    empty: "No payments in the last 30 days.",
    date: "Paid",
    business: "Business",
    amount: "Amount",
    status: "Status",
    mode: "Mode",
    modes: {
      live: "live",
      test: "test",
      unknown: "—",
    },
    statuses: {
      issued: "issued",
      paid: "paid",
      failed: "failed",
      void: "void",
    },
  },
};
