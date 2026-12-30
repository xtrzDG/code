"use client";

import { cn } from "@/lib/cn";

/**
 * An on/off switch (role="switch"). `label` names it for screen readers
 * when no visible text is next to it.
 */
export function Switch({
  checked,
  onChange,
  label,
  disabled = false,
  describedBy,
  className,
}: {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label: string;
  disabled?: boolean;
  /** The id of a hint read after the label (why it is off, what it does). */
  describedBy?: string;
  className?: string;
}) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      aria-describedby={describedBy}
      title={label}
      disabled={disabled}
      onClick={() => onChange(!checked)}
      className={cn(
        "relative inline-flex size-11 shrink-0 items-center justify-center rounded-lg",
        "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus",
        "disabled:cursor-not-allowed disabled:opacity-50",
        className,
      )}
    >
      <span className={cn("inline-flex h-6 w-11 items-center rounded-full border-2 border-transparent transition-colors",
        checked ? "bg-accent-solid" : "bg-line-strong")}>
      <span
        aria-hidden
        className={cn(
          "inline-block size-5 rounded-full bg-white shadow transition-transform",
          // The knob slides towards the end of the line: right, or left in Hebrew.
          checked ? "translate-x-5 rtl:-translate-x-5" : "translate-x-0",
        )}
      />
      </span>
    </button>
  );
}
