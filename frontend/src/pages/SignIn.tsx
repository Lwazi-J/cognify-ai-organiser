import { CalendarCheck, ListChecks, Moon } from "lucide-react";
import GoogleMark from "../components/GoogleMark";
import Icon from "../components/Icon";

const MESSAGES: Record<string, string> = {
  cancelled: "Sign-in was cancelled. Try again when you are ready.",
  failed: "Sign-in did not finish. Try again.",
  not_configured: "Google sign-in is not set up. Add the client ID and secret to backend/.env and restart.",
};

const FEATURES = [
  { icon: ListChecks, text: "Turn messy notes into tasks you have checked" },
  { icon: CalendarCheck, text: "See what to do first, and why" },
  { icon: Moon, text: "Know when to stop and sleep" },
];

export default function SignIn() {
  const code = new URLSearchParams(window.location.search).get("error");
  const message = code ? (MESSAGES[code] ?? MESSAGES.failed) : null;

  return (
    <main className="login">
      <section className="card">
        <img className="logo" src="/logo.png" alt="" width="136" height="136" />
        <h1 className="wordmark">Cognify</h1>
        <p className="muted">Know what to do first, and when to stop.</p>
        <ul className="features">
          {FEATURES.map((feature) => (
            <li key={feature.text}>
              <Icon icon={feature.icon} />
              <span>{feature.text}</span>
            </li>
          ))}
        </ul>
        {message && <p role="alert" className="notice">{message}</p>}
        <a className="google-button" href="/auth/login">
          <GoogleMark />
          Sign in with Google
        </a>
        <p className="muted small">Cognify reads your calendar. It never changes it.</p>
      </section>
    </main>
  );
}
