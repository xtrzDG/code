/**
 * `phoneNumbers.*` texts of a phone number the platform rents for the
 * business: the phone channel card's "Get a number", its search dialog,
 * the rented number and a request to the team, in English: the reference
 * that the other languages are typed against.
 */

export const phoneNumbersEn = {
  panel: {
    off: "This number is not answering calls yet.",
    enableAnswering: "Turn on call answering",
    publishToAnswer: "Publish changes and turn on calls",
    activating: "Turning on call answering…",
    billingNeeded: "Calls are off. Check your plan or subscription.",
    billingAction: "Check billing",
    channelNeeded: "The phone channel needs to be reconnected.",
    enableFailed: "The phone service could not connect this number. Try again.",
    changed: "The line changed. Refresh its status and try again.",
    noNumber: "Rent a number for calls. On a paid plan, the monthly fee starts when you rent it.",
    getNumber: "Get a number",
    rentedTitle: "Your number from us",
    monthly: "{price} a month",
    answering: "Answers with your assistant",
    connecting: "Connecting to your assistant…",
    waitsForPublish: "Not answering yet: publish your assistant with phone calls on, and it answers on this number.",
    releasing: "Being given back",
    giveBackHint: "To give the number back, disconnect the phone channel. It stops being billed and returns to the carrier.",
    /** A rented number has no inbox for texts (the platform sets no SMS address on it). */
    callsOnly: "Calls only: text messages sent to this number are not read.",
    requestTitle: "Number requested",
    requestText: "A {type} number in {country}. Our team arranges it and writes to you; it can take a few working days.",
    requestTextCity: "A {type} number in {country}, near {city}. Our team arranges it and writes to you; it can take a few working days.",
    cancelRequest: "Cancel the request",
    requestCancelled: "Request cancelled",
    ownerOnly: "Only an owner can take a number.",
    loading: "Loading your phone number…",
    disconnectReleases: "{number} goes back to the carrier when you disconnect, for good: it stops being billed, and the same number may not be available again.",
  },
  tunnel: {
    title: "Phone calls",
    text: "You can rent a number now or later in Channels. Once call answering is on, your assistant answers in your customers’ language.",
  },
  dialog: {
    title: "Get a phone number",
    description: "A number in the country you choose, billed monthly with your plan.",
    country: "Country",
    countriesNow: "Get it now",
    countriesTeam: "Arranged by our team",
    type: "Kind of number",
    city: "City or area",
    cityHint: "Optional: we look for numbers near it.",
    search: "Find numbers",
    searching: "Looking for numbers…",
    close: "Close",
  },
  types: {
    local: "local",
    mobile: "mobile",
    toll_free: "toll-free",
  },
  typeOptions: {
    local: "Local (a city line)",
    mobile: "Mobile",
    toll_free: "Toll-free",
  },
  offers: {
    title: "Numbers you can take now",
    price: "{price} a month for any of them",
    none: "No free numbers of this kind there right now. Try without a city, another kind, or ask our team.",
    take: "Take",
    takeLabel: "Take {number}",
  },
  confirm: {
    title: "Take {number}?",
    price: "The monthly price is {price}.",
    channel: "On a paid plan the rental fee starts immediately. A rental month that starts during a free trial is included. After renting, turn on call answering from the phone card if it is off.",
    giveBack: "You can give it back any time by disconnecting the phone channel.",
    callsOnly: "It takes calls only: text messages sent to it are not read.",
    take: "Take the number",
    back: "Back to the list",
    done: "{number} is yours",
  },
  request: {
    requires_documents: "In this country the regulator asks for your business's documents before a number is issued. Our team arranges it with you.",
    on_request: "Our team arranges numbers of this kind here by hand.",
    ask: "Ask our team",
    sent: "Request sent: our team will write to you",
  },
  refusals: {
    numberTaken: "Someone has just taken this number. Search again and pick another one.",
    priceChanged: "The price of this kind of number has changed. Search again to see the new price.",
    paymentMethodRequired: "Numbers come with a paid plan or a card on file. Add a card or pay in Billing, then take the number.",
  },
} as const;
