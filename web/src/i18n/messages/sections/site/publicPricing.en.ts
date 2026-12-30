/** `publicPricing.*`: honest prices on the public site (conversions, setup options, testimonials), English. */

export const publicPricingEn = {
  volume: {
    title: "Need a different volume? Build your plan",
    name: "Custom volume",
    daily: "A typical day × 30 days",
    exact: "Monthly volume",
    direct: "Set monthly totals",
    estimate: "Estimate from a day",
    calls: "Calls per day",
    length: "Minutes per call",
    chats: "Chats per day",
    minutes: "Minutes per month",
    dialogs: "Chats per month",
    amount: "{price} per month",
    included: "{minutes} min · {dialogs} chats · {rate} per extra minute",
    contact: "Contact us",
    required: "Enter whole numbers and at least one minute or chat.",
    large: "For this volume we’ll work out a price with you.",
    current: "Current plan",
    start: "Create an account",
  },
  converted: "{price} a month in your currency",
  billedIn: "Plans for this country are billed in {currency}.",
  conversionNote: "≈ amounts are a guide only: converted from euros at {source} as of {date}; you pay in euros.",
  rateSources: {
    nbg: "the official rate of the National Bank of Georgia",
    ecb: "the reference rate of the European Central Bank",
    official: "the official rates of the central banks",
    planning: "the platform's planning rate (not a bank's rate)",
  },
  setup: {
    title: "Set it up yourself, or let us do it",
    subtitle: "The same assistant either way. You choose when you subscribe.",
    selfTitle: "On your own",
    selfPrice: "Free",
    selfPoints: {
      guide: "A guide of eight short steps, with ready answers for your kind of business",
      test: "A test chat and automatic checks before launch",
      channels: "You connect the channels with step-by-step help",
    },
    doneTitle: "Done for you",
    donePrice: "{price} once",
    donePoints: {
      knowledge: "We fill in your prices, menu and rules from your site or files",
      channels: "We connect your channels and phone forwarding",
      launch: "We test the assistant with you and launch it together",
    },
  },
  testimonials: {
    title: "What owners say",
  },
} as const;
