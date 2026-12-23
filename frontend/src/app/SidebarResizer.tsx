import { useState, type KeyboardEvent, type PointerEvent } from "react";

const MIN = 200;
const MAX = 420;
const DEFAULT = 250;
const STEP = 16;

function saved(): number {
  try {
    return Number(localStorage.getItem("sidebar")) || DEFAULT;
  } catch {
    return DEFAULT;
  }
}

const clamp = (width: number) => Math.min(MAX, Math.max(MIN, Math.round(width)));

function apply(width: number) {
  document.documentElement.style.setProperty("--side", `${width}px`);
}

/** The draggable edge of the left pane. Arrow keys work too; double-click restores the default. */
export default function SidebarResizer() {
  const [width, setWidth] = useState(() => {
    const start = clamp(saved());
    apply(start);
    return start;
  });

  function resize(next: number) {
    const value = clamp(next);
    apply(value);
    setWidth(value);
    try {
      localStorage.setItem("sidebar", String(value));
    } catch {
      // Storage can be blocked; the width then lasts until the page is reloaded.
    }
  }

  function drag(event: PointerEvent<HTMLDivElement>) {
    // Only while the button is held: the handle captures the pointer on press.
    if (event.currentTarget.hasPointerCapture(event.pointerId)) resize(event.clientX);
  }

  function press(event: PointerEvent<HTMLDivElement>) {
    event.preventDefault(); // stops the drag selecting text
    event.currentTarget.setPointerCapture(event.pointerId);
  }

  function key(event: KeyboardEvent) {
    const next = { ArrowLeft: width - STEP, ArrowRight: width + STEP, Home: MIN, End: MAX }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    resize(next);
  }

  return (
    <div
      className="resizer"
      role="separator"
      aria-orientation="vertical"
      aria-label="Resize the sidebar"
      aria-valuemin={MIN}
      aria-valuemax={MAX}
      aria-valuenow={width}
      tabIndex={0}
      title="Drag to resize. Double-click to reset."
      onPointerDown={press}
      onPointerMove={drag}
      onDoubleClick={() => resize(DEFAULT)}
      onKeyDown={key}
    />
  );
}
