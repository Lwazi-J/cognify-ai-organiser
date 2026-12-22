import type { LucideIcon } from "lucide-react";

/** Defines the logo's gradient once, so every icon can be stroked with it. */
export function IconGradient() {
  return (
    <svg width="0" height="0" aria-hidden="true" style={{ position: "absolute" }}>
      <defs>
        <linearGradient id="cognify-gradient" gradientUnits="userSpaceOnUse" x1="3" y1="21" x2="21" y2="3">
          <stop offset="0" stopColor="#ff7c33" />
          <stop offset="0.35" stopColor="#ff477d" />
          <stop offset="0.7" stopColor="#a558c4" />
          <stop offset="1" stopColor="#2f7bf6" />
        </linearGradient>
      </defs>
    </svg>
  );
}

/** Rounded strokes to match the dashes of the logo. Decorative: pair with a text label. */
export default function Icon({ icon: Glyph, size = 22 }: { icon: LucideIcon; size?: number }) {
  return <Glyph size={size} strokeWidth={2.25} stroke="url(#cognify-gradient)" aria-hidden="true" />;
}
