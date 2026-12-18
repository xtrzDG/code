"use client";

/**
 * Where the owner is in the tunnel: eight stations on a line that fills as
 * they go deeper. A station they may jump to (one already reached, or done)
 * is a button; the current one is marked `aria-current="step"`, with the
 * step's name right under its dot (aligned to the rail's end for the first
 * and the last). When eight touch targets cannot fit on a line, numbered
 * stations wrap into a grid with the current step count above them.
 */

import { IconCheck } from "@/components/icons";
import { useI18n } from "@/i18n/client";
import { cn } from "@/lib/cn";
import { placeIndex, TUNNEL_STEPS, type RailState, type TunnelPlace, type TunnelStep } from "@/lib/tunnel/steps";

/**
 * The line's fill at each station (a class, since the Content Security
 * Policy refuses a style attribute): station k of the eight fills k/7.
 */
const RAIL_FILLS = [
  "[transform:translateY(-50%)_scaleX(0)]",
  "[transform:translateY(-50%)_scaleX(0.142857)]",
  "[transform:translateY(-50%)_scaleX(0.285714)]",
  "[transform:translateY(-50%)_scaleX(0.428571)]",
  "[transform:translateY(-50%)_scaleX(0.571429)]",
  "[transform:translateY(-50%)_scaleX(0.714286)]",
  "[transform:translateY(-50%)_scaleX(0.857143)]",
  "[transform:translateY(-50%)_scaleX(1)]",
] as const;

export interface TunnelRailProps {
  place: TunnelPlace;
  states: Record<TunnelStep, RailState>;
  /** Steps the owner may open from the rail (null: none, e.g. while saving). */
  canOpen: (step: TunnelStep) => boolean;
  onOpen: (step: TunnelStep) => void;
}

export function TunnelRail({ place, states, canOpen, onOpen }: TunnelRailProps) {
  const { t } = useI18n();
  const current = placeIndex(place);
  const last = TUNNEL_STEPS.length - 1;

  return (
    <nav aria-label={t("tunnel.railLabel")} className="@container/rail min-w-0 flex-1">
      <div className="@min-[22rem]/rail:pb-4">
        <span className="block text-center text-xs font-medium text-ink-muted tabular-nums @min-[22rem]/rail:hidden">
          {Math.min(current + 1, TUNNEL_STEPS.length)} / {TUNNEL_STEPS.length}
        </span>
        <ol className="relative grid grid-cols-2 justify-items-center @min-[11rem]/rail:grid-cols-4 @min-[22rem]/rail:flex @min-[22rem]/rail:items-center @min-[22rem]/rail:justify-between">
          <span aria-hidden className="absolute inset-x-5.5 top-1/2 hidden @min-[22rem]/rail:block h-px -translate-y-1/2 bg-line" />
          <span
            aria-hidden
            className={cn(
              "tunnel-rail-fill absolute inset-x-5.5 top-1/2 hidden @min-[22rem]/rail:block h-0.5 -translate-y-1/2 rounded-full bg-gradient-to-r from-accent-solid via-tone-sand to-accent-solid",
              RAIL_FILLS[Math.min(current, last)],
            )}
          />
          {TUNNEL_STEPS.map((step, index) => {
            const isCurrent = index === current;
            const state = isCurrent ? "current" : states[step];
            const label = `${index + 1}. ${t(`tunnel.steps.${step}`)} (${t(`tunnel.stepState.${state}`)})`;
            const dot = (
              <span
                className={cn(
                  "relative flex size-6 items-center justify-center rounded-full border text-xs font-semibold tabular-nums transition-all duration-(--motion-slow) group-hover:scale-110 @min-[22rem]/rail:size-5",
                  isCurrent && "border-accent bg-accent-solid text-on-accent shadow-[0_0_0_4px_color-mix(in_oklab,var(--accent-solid)_25%,transparent)] @min-[22rem]/rail:size-6",
                  !isCurrent && state === "done" && "border-accent-solid bg-accent-solid text-on-accent",
                  !isCurrent && state === "skipped" && "border-dashed border-line-strong bg-surface",
                  !isCurrent && state === "todo" && "border-line-strong bg-surface",
                )}
              >
                <span className="@min-[22rem]/rail:hidden" aria-hidden>{index + 1}</span>
                {!isCurrent && state === "done" ? <IconCheck className="hidden size-3 @min-[22rem]/rail:block" aria-hidden /> : null}
              </span>
            );
            return (
              <li key={step} className="relative z-10 flex" data-rail-step={isCurrent ? "current" : undefined}>
                {canOpen(step) && !isCurrent ? (
                  <button
                    type="button"
                    onClick={() => onOpen(step)}
                    aria-label={label}
                    title={t(`tunnel.steps.${step}`)}
                    className="group flex size-11 cursor-pointer items-center justify-center rounded-full"
                  >
                    {dot}
                  </button>
                ) : (
                  <span
                    role="img"
                    aria-label={label}
                    aria-current={isCurrent ? "step" : undefined}
                    title={t(`tunnel.steps.${step}`)}
                    className="flex size-11 items-center justify-center"
                  >
                    {dot}
                  </span>
                )}
                {isCurrent ? <StepLabel text={t(`tunnel.steps.${step}`)} edge={index === 0 ? "start" : index === last ? "end" : null} /> : null}
              </li>
            );
          })}
        </ol>
      </div>
    </nav>
  );
}

/** The current step's name under its dot (the dot's button already names it for screen readers). */
function StepLabel({ text, edge }: { text: string; edge: "start" | "end" | null }) {
  return (
    <span
      aria-hidden
      data-rail-label
      className={cn(
        "pointer-events-none absolute top-full mt-0.5 hidden text-xs font-medium whitespace-nowrap text-ink-muted @min-[22rem]/rail:block",
        edge === "start" ? "start-0" : edge === "end" ? "end-0" : "start-1/2 -translate-x-1/2 rtl:translate-x-1/2",
      )}
    >
      {text}
    </span>
  );
}
