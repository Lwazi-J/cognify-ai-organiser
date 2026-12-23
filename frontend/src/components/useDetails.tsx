import { useEffect, useState, type FocusEvent, type MouseEvent } from "react";
import { createPortal } from "react-dom";

export type Details = { title: string; lines: string[] };
type Shown = Details & { left: number; top: number; above: boolean; pinned: boolean };

const WIDTH = 260;

/** A small card about whatever is pointed at. A click keeps it open, which also serves touch screens. */
export function useDetails() {
  const [shown, setShown] = useState<Shown>();
  const open = shown !== undefined;

  useEffect(() => {
    if (!open) return;
    const close = () => setShown(undefined);
    const key = (event: KeyboardEvent) => event.key === "Escape" && close();
    const press = (event: PointerEvent) => {
      if (!(event.target as Element).closest("[data-details]")) close();
    };
    window.addEventListener("keydown", key);
    window.addEventListener("pointerdown", press);
    return () => {
      window.removeEventListener("keydown", key);
      window.removeEventListener("pointerdown", press);
    };
  }, [open]);

  function show(element: Element, details: Details, pinned: boolean) {
    const box = element.getBoundingClientRect();
    const left = Math.max(8, Math.min(box.left, window.innerWidth - WIDTH - 8)) + window.scrollX;
    // Below the thing pointed at, or above it near the foot of the window. Measured on the page,
    // not the window, so that the card stays with its subject when the page scrolls.
    const above = box.bottom + 150 > window.innerHeight;
    const top = (above ? box.top - 6 : box.bottom + 6) + window.scrollY;
    setShown((current) => (current?.pinned && !pinned ? current : { ...details, left, top, above, pinned }));
  }
  const leave = () => setShown((current) => (current?.pinned ? current : undefined));

  /** The handlers for one element that has details. */
  const about = (details: Details) => ({
    "data-details": true,
    onMouseEnter: (event: MouseEvent) => show(event.currentTarget, details, false),
    onMouseLeave: leave,
    onFocus: (event: FocusEvent) => show(event.currentTarget, details, false),
    onBlur: leave,
    onClick: (event: MouseEvent) => show(event.currentTarget, details, true),
  });

  const card = shown && createPortal(
    <div className="details card" role="tooltip" data-details
      style={{ left: shown.left, top: shown.top, width: WIDTH, translate: shown.above ? "0 -100%" : undefined }}>
      <strong>{shown.title}</strong>
      {shown.lines.map((line) => <span key={line}>{line}</span>)}
    </div>,
    document.body,
  );

  return { about, card };
}
