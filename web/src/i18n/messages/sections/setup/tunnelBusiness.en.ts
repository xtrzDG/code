/**
 * `tunnelBusiness.*`: the first two screens of "Create an AI assistant":
 * what the business is (name, kind, the one or two things customers of
 * that kind always ask) and where it is (country, city, address,
 * languages). English is the reference.
 */

export const tunnelBusinessEn = {
  first: {
    title: "Try your first service",
    description: "Add one service and its price. Your assistant will answer a customer’s question here in a private test.",
    choose: "Choose your business type",
    service: "Service or item name",
    invalidPrice: "Enter a price in the currency shown.",
    loadError: "Couldn’t load the business options.",
    retry: "We couldn’t finish the preview. Try again to continue from the last saved step.",
    try: "Save and try it",
    question: "How much does \"{service}\" cost?",
    temporaryName: "My business",
    checklist: "Finish setup",
    full: "Open the full setup",
    details: "Review business details",
    call: "Call me",
    calling: "Test call requested",
  },
  business: {
    title: "What's your business called?",
    text: "We'll create an assistant that answers your customers for you, day and night.",
    name: "Business name",
    namePlaceholder: "For example, Trattoria da Marco",
    kindTitle: "What do you do?",
    kindHint: "Pick the closest one. It decides what your assistant asks, books and knows.",
    kindFixed: "You chose this when the assistant was created; it can't be changed.",
    legalReview: "Businesses of this kind get a short legal check before the assistant goes live.",
    detailsTitle: "One more thing customers always ask",
    errors: {
      name: "Write the name of your business.",
      kind: "Choose what your business does.",
    },
  },
  place: {
    title: "Where are you?",
    text: "Your country sets the currency, the time zone and your customers' languages. We've filled in what we could.",
    country: "Country",
    countryHint: "Prices in {currency}",
    countryFixed: "The country can't be changed once the assistant exists.",
    city: "City",
    cityPlaceholder: "For example, Milan",
    address: "Address",
    addressPlaceholder: "Street and number",
    addressHint: "The assistant tells customers how to find you.",
    addressOptional: "optional",
    languages: "Languages your customers write in",
    languagesHint: "The assistant answers each customer in their language, among these.",
    defaultLanguage: "First greeting in",
    timezone: "Time zone",
    creating: "Creating your assistant…",
    errors: {
      country: "Choose your country.",
      city: "Write your city: it tells customers and the assistant where you are.",
      languages: "Choose at least one language.",
      address: "Write your address: customers need it to find you.",
      restricted: "Businesses from this country can't be created.",
    },
  },
} as const;
