import { useEffect, useRef } from "react";

/** Re-run `tick` every few seconds while the tab is visible. */
export function useLive(tick: () => void, active: boolean, ms = 5000) {
  const latest = useRef(tick);
  latest.current = tick;
  useEffect(() => {
    if (!active) return;
    const id = window.setInterval(() => { if (document.visibilityState === "visible") latest.current(); }, ms);
    return () => window.clearInterval(id);
  }, [active, ms]);
}
