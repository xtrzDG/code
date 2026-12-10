/** `legalPages.*`: the public legal and contact pages (/[locale]/terms, privacy, dpa, security, contact), English. */

export const legalPagesEn = {
  nav: {
    terms: "Terms of Service",
    privacy: "Privacy Policy",
    dpa: "Data Processing Agreement",
    security: "Security",
    contact: "Contact",
  },
  descriptions: {
    terms: "The terms on which businesses use the AI assistant platform: the service, payment, trial, liability and ending the agreement.",
    privacy: "What personal data the platform processes about business owners and their team, why, for how long and how to exercise your rights.",
    dpa: "The data processing agreement every business accepts before going live: how customers' data is processed on its behalf, and by which sub-processors.",
    security: "How the platform protects data: encryption, access control, backups, monitoring and how to report a vulnerability.",
    contact: "Who provides the AI assistant platform and how to reach a person: support channels and the operator's details.",
  },
  footerLabel: "Legal and contact",
  draftTitle: "Draft",
  draftText: "A lawyer has not reviewed this text yet, and the fields in square brackets are still to be filled. It is published so you can read what the service will offer; it is not yet in force as written.",
  document: {
    upcoming: "A new version takes effect on {date}; it is already published.",
    otherLanguage: "This text is not available in your language yet; it is shown in {language}.",
    // A translated text: the English one binds (the DPA is accepted in English).
    translation: {
      title: "Courtesy translation",
      text: "This translation is provided for your convenience only. The English version is the legally binding text and prevails in case of any difference.",
      englishLink: "Read the English version",
      showEnglish: "Show the English version",
      showTranslation: "Show the translation",
    },
  },
  unavailable: "The text could not be loaded right now. Please try again later.",
  dpaLead: "Every business on the platform accepts this agreement in its cabinet before going live; it says how customers' data is processed on the business's behalf.",
  related: "Other documents",
  contactTitle: "Contact",
  contactLead: "Who provides the service and how to reach a person.",
  // The operator line of every public page's footer and the top of the Terms and the Privacy Policy
  // ({name}, {id}, {address}: the registry's wording, never translated; src/lib/publicSite/operator.ts).
  operatorNotice: {
    title: "Service operator",
    operatedBy: "{app} is operated by Individual Entrepreneur {name} (Georgia), ID {id}.",
    address: "Legal address: {address}.",
    contact: "Contact:",
    stripePayers:
      "Clients who pay through Stripe (the United States, the European Union and Israel) contract with {name} as a sole proprietor in the United States, who receives their payments and issues their invoices.",
  },
  operatorTitle: "Operator",
  legalName: "Name",
  address: "Address",
  taxId: "Tax number",
  country: "Country",
  email: "E-mail",
  operatorMissing: "The operator's address and registration details will be published here before the service opens to customers.",
  supportTitle: "Write to us",
  supportWhatsApp: "WhatsApp",
  supportTelegram: "Telegram",
  supportEmail: "E-mail",
  supportMissing: "The support contacts will appear here before the service opens to customers.",
  securityReportTitle: "Found a vulnerability?",
  securityReportText: "Please report it privately; how to do it is in our security.txt.",
  securityReportLink: "Open the rules for security researchers",
} as const;
