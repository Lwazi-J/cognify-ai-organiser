import { Moon, Sun } from "lucide-react";
import { useState } from "react";
import Icon from "../components/Icon";

/** Switches between dark and light and remembers the choice. index.html applies it before the page draws. */
export default function ThemeToggle() {
  const [light, setLight] = useState(document.documentElement.dataset.theme === "light");
  const label = light ? "Dark mode" : "Light mode";

  function toggle() {
    const theme = light ? "dark" : "light";
    document.documentElement.dataset.theme = theme;
    try {
      localStorage.setItem("theme", theme);
    } catch {
      // Storage can be blocked; the choice then lasts until the page is reloaded.
    }
    setLight(!light);
  }

  return (
    <button type="button" className="theme" onClick={toggle} aria-label={label} title={label}>
      <Icon icon={light ? Moon : Sun} size={20} />
      <span>{label}</span>
    </button>
  );
}
