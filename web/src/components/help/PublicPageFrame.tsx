import type { ReactNode } from "react";

import { OperatorNotice } from "@/components/legal/OperatorNotice";
import { TopBar } from "@/components/shell/TopBar";
import { getI18n } from "@/i18n/server";
import { hasSession } from "@/server/api";

/**
 * The frame of the public help and status pages: the top bar (with sign
 * out for someone signed in), the page and who operates the service. Anyone may read them, signed in
 * or not.
 */
export async function PublicPageFrame({ children }: { children: ReactNode }) {
  const [signedIn, { t }] = await Promise.all([hasSession(), getI18n()]);
  return (
    <div className="flex min-h-dvh flex-col">
      <TopBar signedIn={signedIn} />
      <main id="main" className="mx-auto w-full max-w-4xl flex-1 px-4 py-8 sm:px-6 lg:py-12">
        {children}
      </main>
      <footer className="border-t border-line">
        <OperatorNotice t={t} className="mx-auto w-full max-w-4xl px-4 py-5 text-xs text-ink-subtle sm:px-6 [&_a]:inline-flex [&_a]:min-h-11 [&_a]:items-center" />
      </footer>
    </div>
  );
}
