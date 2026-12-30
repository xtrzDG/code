"use client";

/**
 * The screens of the tunnel, moving with depth: going on, the screen
 * flies towards the viewer and fades while the next one comes out of the
 * distance (small, blurred, tipped back); going back, the other way round.
 * With reduced motion the screens only cross-fade (MotionConfig drops the
 * movement; the blur is left out here too).
 */

import { AnimatePresence, type Variants } from "motion/react";
import * as m from "motion/react-m";
import { createContext, useContext, type ReactNode } from "react";

import { useMotionPreference } from "@/components/motion/MotionPreference";
import { useHydrated } from "@/lib/csp/clientStyle";
import { EASINGS, springTransition } from "@/lib/motion";

/** 1: deeper, -1: back out. */
type Direction = 1 | -1 | 0;

function depthVariants(reduced: boolean): Variants {
  if (reduced) {
    return {
      enter: { opacity: 0 },
      center: { opacity: 1, transition: { duration: 0.2 } },
      exit: { opacity: 0, transition: { duration: 0.15 } },
    };
  }
  return {
    enter: (direction: Direction) => ({
      opacity: 0,
      scale: direction < 0 ? 1.12 : 0.82,
      z: direction < 0 ? 120 : -260,
      rotateX: direction < 0 ? -6 : 8,
      y: direction < 0 ? -24 : 36,
      filter: "blur(10px)",
    }),
    center: {
      opacity: 1,
      scale: 1,
      z: 0,
      rotateX: 0,
      y: 0,
      filter: "blur(0px)",
      transition: { ...springTransition("gentle"), opacity: { duration: 0.35 }, filter: { duration: 0.4 } },
      // A filter left on the screen would make it the containing block of fixed children.
      transitionEnd: { filter: "none" },
    },
    exit: (direction: Direction) => ({
      opacity: 0,
      scale: direction < 0 ? 0.86 : 1.16,
      z: direction < 0 ? -200 : 160,
      y: direction < 0 ? 24 : -18,
      filter: "blur(8px)",
      transition: { duration: 0.28, ease: [...EASINGS.exit] },
    }),
  };
}

// AnimatePresence retains the old panel and its props during exit.
// Pass the current step through context so the old controls are inert
// as soon as the route changes, even before the animation starts.
const CurrentStep = createContext<string | null>(null);

interface StageProps {
  placeKey: string;
  direction: Direction;
  children: ReactNode;
}

function StepPanel({ placeKey, direction, children }: StageProps) {
  const current = useContext(CurrentStep);
  const reduced = useMotionPreference().isCalm;
  // The screen in the server's HTML stands still: motion would write its
  // resting values as a style attribute, which the CSP refuses. From
  // hydration on, every screen moves in and out.
  const hydrated = useHydrated();
  return (
    <m.div
      inert={current !== placeKey}
      custom={direction}
      variants={hydrated ? depthVariants(reduced) : undefined}
      initial="enter"
      animate={hydrated ? "center" : undefined}
      exit="exit"
      className="origin-[50%_30%] transform-3d"
    >
      {children}
    </m.div>
  );
}

export function TunnelStage(props: StageProps) {
  return (
    <div className="tunnel-stage relative">
      <CurrentStep.Provider value={props.placeKey}>
        <AnimatePresence mode="wait" custom={props.direction} initial={false}>
          <StepPanel key={props.placeKey} {...props} />
        </AnimatePresence>
      </CurrentStep.Provider>
    </div>
  );
}
