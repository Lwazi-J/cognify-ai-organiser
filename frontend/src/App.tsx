import {
  CalendarDays,
  CalendarRange,
  ListChecks,
  LogOut,
  MessageCircleQuestion,
  NotebookPen,
  Settings,
  ShieldCheck,
  Sun,
} from "lucide-react";
import { useEffect, useState } from "react";
import { fetchMe, signOut, type User } from "./api";
import Icon, { IconGradient } from "./components/Icon";
import AddNote from "./pages/AddNote";
import SignIn from "./pages/SignIn";
import Tasks from "./pages/Tasks";

type State = { status: "loading" } | { status: "error" } | { status: "ready"; user: User | null };

// Screens from the UI/UX specification; each is switched on in the phase that builds it.
const NAVIGATION = [
  { icon: Sun, label: "Today" },
  { icon: CalendarRange, label: "Week" },
  { icon: ListChecks, label: "Tasks", path: "#/tasks" },
  { icon: NotebookPen, label: "Add note", path: "#/add" },
  { icon: MessageCircleQuestion, label: "Ask" },
  { icon: CalendarDays, label: "Calendar" },
  { icon: Settings, label: "Settings" },
];

export default function App() {
  const [state, setState] = useState<State>({ status: "loading" });
  const [signOutFailed, setSignOutFailed] = useState(false);
  const [page, setPage] = useState(window.location.hash);

  useEffect(() => {
    const onChange = () => setPage(window.location.hash);
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);

  useEffect(() => {
    fetchMe()
      .then((user) => setState({ status: "ready", user }))
      .catch(() => setState({ status: "error" }));
  }, []);

  if (state.status === "loading") return <p role="status" className="status">Loading…</p>;
  if (state.status === "error") {
    return (
      <p role="alert" className="status">
        Cognify cannot be reached. Check that the server is running, then reload.
      </p>
    );
  }
  if (!state.user) {
    return (
      <>
        <IconGradient />
        <SignIn />
      </>
    );
  }

  const { user } = state;
  const handleSignOut = () =>
    signOut()
      .then(() => setState({ status: "ready", user: null }))
      .catch(() => setSignOutFailed(true));

  return (
    <div className="shell">
      <IconGradient />
      <header>
        <span className="brand">
          <img src="/logo.png" alt="" width="36" height="36" />
          <strong className="wordmark">Cognify</strong>
        </span>
        <span className="email">{user.email}</span>
        <button type="button" className="ghost" onClick={handleSignOut}>
          <Icon icon={LogOut} size={18} />
          Sign out
        </button>
      </header>
      <nav aria-label="Main">
        <ul>
          {NAVIGATION.map((item) => (
            <li key={item.label}>
              {item.path ? (
                <a href={item.path} aria-current={page === item.path ? "page" : undefined}>
                  <Icon icon={item.icon} />
                  {item.label}
                </a>
              ) : (
                <span aria-disabled="true">
                  <Icon icon={item.icon} />
                  {item.label}
                  <small>Soon</small>
                </span>
              )}
            </li>
          ))}
        </ul>
      </nav>
      <main className="content">
        {signOutFailed && <p role="alert" className="notice">Sign-out did not finish. Try again.</p>}
        {page === "#/add" ? (
          <AddNote />
        ) : page === "#/tasks" ? (
          <Tasks />
        ) : (
          <>
            <h1>Welcome, {user.name}</h1>
            <section className="card row">
              <Icon icon={ShieldCheck} size={28} />
              {user.calendar_granted ? (
                <p>Calendar access: allowed, read only.</p>
              ) : (
                <p>
                  Calendar access: not allowed. <a href="/auth/login">Allow access</a>
                </p>
              )}
            </section>
          </>
        )}
      </main>
    </div>
  );
}
