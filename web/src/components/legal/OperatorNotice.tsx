import type { Translator } from "@/i18n/translate";
import { cn } from "@/lib/cn";
import { SERVICE_OPERATOR } from "@/lib/publicSite/operator";

/**
 * "Assistant Workshop is operated by Individual Entrepreneur … Contact: …":
 * the operator's identity in the page's language, its registry details
 * as the registry writes them, the e-mail as a link.
 */
export function OperatorNotice({ t, className }: { t: Translator["t"]; className?: string }) {
  const { name, registrationId, address, email } = SERVICE_OPERATOR;
  return (
    <p className={cn("text-pretty", className)} data-testid="operator-notice">
      {t("legalPages.operatorNotice.operatedBy", { app: t("common.appName"), name, id: registrationId })}{" "}
      {t("legalPages.operatorNotice.address", { address })}{" "}
      {t("legalPages.operatorNotice.contact")}{" "}
      <a href={`mailto:${email}`} className="underline-offset-4 hover:text-ink hover:underline">
        {email}
      </a>
    </p>
  );
}

/**
 * The operator at the top of the Terms and the Privacy Policy: who the
 * user contracts with. Clients who pay through Stripe (the European
 * Union, the United States and Israel, `app/registries/billing/payment_regions.py`)
 * contract with the same person as an individual resident in Italy, the
 * holder of the Stripe account that receives their payments and issues
 * their invoices (STRIPE_SELLER_* on the API, set on Render only).
 */
export function OperatorCard({ t }: { t: Translator["t"] }) {
  return (
    <section className="rounded-2xl border border-line bg-surface p-5 text-sm" aria-labelledby="service-operator" data-testid="operator-card">
      <h2 id="service-operator" className="mb-1.5 font-medium text-ink">
        {t("legalPages.operatorNotice.title")}
      </h2>
      <OperatorNotice t={t} className="text-ink-muted" />
      <p className="mt-2 text-pretty text-ink-muted" data-testid="operator-stripe-payers">
        {t("legalPages.operatorNotice.stripePayers", { name: SERVICE_OPERATOR.name })}
      </p>
    </section>
  );
}
