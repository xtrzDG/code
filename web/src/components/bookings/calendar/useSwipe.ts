"use client";

import { useRef, type TouchEvent } from "react";

/** A finger must travel this far sideways (px), and twice as far as up or down, to swipe. */
const SWIPE_DISTANCE = 64;

/**
 * A sideways swipe on a phone's grid that cannot scroll sideways itself
 * (one place, a day): `onSwipe(1)` for the next day (a swipe towards the
 * start edge, as a page turns), `onSwipe(-1)` for the previous one. A
 * grid that scrolls sideways, or a booking being moved, keeps the finger.
 */
export function useSwipe({
  onSwipe,
  isRtl,
  isBusy,
}: {
  onSwipe: (step: -1 | 1) => void;
  isRtl: boolean;
  isBusy: () => boolean;
}) {
  const start = useRef<{ x: number; y: number } | null>(null);
  return {
    onTouchStart: (event: TouchEvent<HTMLElement>) => {
      const touch = event.touches[0];
      const element = event.currentTarget;
      const scrollsSideways = element.scrollWidth > element.clientWidth + 1;
      start.current = touch && event.touches.length === 1 && !scrollsSideways ? { x: touch.clientX, y: touch.clientY } : null;
    },
    onTouchEnd: (event: TouchEvent<HTMLElement>) => {
      const from = start.current;
      const touch = event.changedTouches[0];
      start.current = null;
      if (!from || !touch || isBusy()) {
        return;
      }
      const dx = touch.clientX - from.x;
      const dy = touch.clientY - from.y;
      if (Math.abs(dx) < SWIPE_DISTANCE || Math.abs(dx) < 2 * Math.abs(dy)) {
        return;
      }
      const towardsStart = isRtl ? dx > 0 : dx < 0;
      onSwipe(towardsStart ? 1 : -1);
    },
  };
}
