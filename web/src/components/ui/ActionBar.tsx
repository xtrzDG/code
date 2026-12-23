import type { ReactNode } from "react";

import { cn } from "@/lib/cn";

/**
 * The last row of an editing surface. Status stays at the reading start.
 * Descriptive text may wrap without pushing the one forward action out of
 * reach. The status slot accepts an existing live region (status or alert).
 */
export function ActionBar({
  result,
  children,
  className,
  inForm,
}: {
  result?: ReactNode;
  children: ReactNode;
  className?: string;
  inForm?: boolean;
}) {
  return (
    <footer
      data-action-bar=""
      data-modal-footer={inForm ? "" : undefined}
      className={cn(
        "flex shrink-0 flex-wrap items-center gap-x-3 gap-y-2 border-t border-line bg-surface px-4 py-3 text-sm text-ink",
        className,
      )}
    >
      {result ? <div className="min-w-0 grow basis-28 [overflow-wrap:anywhere]">{result}</div> : null}
      <div className="ms-auto flex min-w-0 max-w-full flex-wrap items-center justify-end gap-2">{children}</div>
    </footer>
  );
}
