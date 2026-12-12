"use client";

import { useEffect, useId, useRef, type KeyboardEvent, type ReactNode } from "react";

import { ScrollRow } from "@/components/ui/ScrollRow";
import { cn } from "@/lib/cn";

export interface TabItem<Key extends string> {
  key: Key;
  label: ReactNode;
}

/**
 * In-page tabs (WAI-ARIA tablist): arrow keys, Home and End move between
 * tabs; only the selected panel is rendered. A row too wide for the screen
 * scrolls sideways with its hidden side faded out, and keeps the chosen tab
 * in view.
 */
export function Tabs<Key extends string>({
  label,
  tabs,
  selected,
  onSelect,
  children,
  collapsed,
  className,
}: {
  label: string;
  tabs: readonly TabItem<Key>[];
  selected: Key;
  onSelect: (key: Key) => void;
  /** The selected tab's panel. */
  children: ReactNode;
  /** When only the default content is useful, show a disclosure instead of the tab strip. */
  collapsed?: ReactNode;
  className?: string;
}) {
  const id = useId();
  const buttons = useRef<Map<Key, HTMLButtonElement>>(new Map());

  // A newly chosen tab comes into view (not on the first render: the page must not jump).
  const shown = useRef(selected);
  useEffect(() => {
    if (shown.current !== selected) {
      shown.current = selected;
      buttons.current.get(selected)?.scrollIntoView?.({ block: "nearest", inline: "nearest" });
    }
  }, [selected]);

  const move = (event: KeyboardEvent<HTMLButtonElement>, index: number) => {
    const last = tabs.length - 1;
    let target: number;
    if (event.key === "Home") target = 0;
    else if (event.key === "End") target = last;
    else if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      const rtl = getComputedStyle(event.currentTarget).direction === "rtl";
      const step = (event.key === "ArrowRight") !== rtl ? 1 : -1;
      target = (index + step + tabs.length) % tabs.length;
    } else return;
    event.preventDefault();
    const tab = tabs[target];
    if (tab) {
      onSelect(tab.key);
      buttons.current.get(tab.key)?.focus();
    }
  };

  return (
    <div className={className}>
      {collapsed ?? (
        <ScrollRow className="-mx-4 px-4 sm:mx-0 sm:px-0">
          <div role="tablist" aria-label={label} className="flex min-w-max gap-1 rounded-xl bg-surface-muted p-1">
            {tabs.map((tab, index) => {
              const isSelected = tab.key === selected;
              return (
                <button
                  key={tab.key}
                  ref={(node) => {
                    if (node) {
                      buttons.current.set(tab.key, node);
                    } else {
                      buttons.current.delete(tab.key);
                    }
                  }}
                  type="button"
                  role="tab"
                  id={`${id}-tab-${tab.key}`}
                  aria-selected={isSelected}
                  aria-controls={`${id}-panel`}
                  tabIndex={isSelected ? 0 : -1}
                  onClick={() => onSelect(tab.key)}
                  onKeyDown={(event) => move(event, index)}
                  className={cn(
                    "inline-flex h-9 items-center gap-1.5 rounded-lg px-3 text-sm font-medium whitespace-nowrap transition-colors",
                    "focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-focus",
                    isSelected ? "bg-surface text-ink ring-1 ring-line-strong/40" : "text-ink-muted hover:text-ink",
                  )}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>
        </ScrollRow>
      )}
      <div role={collapsed ? undefined : "tabpanel"} id={`${id}-panel`} aria-labelledby={collapsed ? undefined : `${id}-tab-${selected}`} className="mt-4">
        {children}
      </div>
    </div>
  );
}
