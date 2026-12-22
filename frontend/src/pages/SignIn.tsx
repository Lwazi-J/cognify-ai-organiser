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
      <section className="pitch">
        <img src="/logo.png" alt="" width="150" height="150" />
        <h1>
          Know what to do first.
          <span className="wordmark"> And when to stop.</span>
        </h1>
        <ul className="features">
          {FEATURES.map((feature) => (
            <li key={feature.text}>
              <span className="badge"><Icon icon={feature.icon} size={24} /></span>
              <span>{feature.text}</span>
            </li>
          ))}
        </ul>
      </section>
      <section className="card signin">
        <h2 className="wordmark">Cognify</h2>
        <p className="muted">Sign in to plan your day.</p>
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
