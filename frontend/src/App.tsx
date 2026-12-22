import { CalendarDays, ListChecks, NotebookPen, Settings as Cog, Sun } from "lucide-react";
import { useEffect, useState } from "react";
import { fetchMe, type User } from "./api";
import Icon, { IconGradient } from "./components/Icon";
import AddNote from "./pages/AddNote";
import Calendar from "./pages/Calendar";
import Settings from "./pages/Settings";
import SignIn from "./pages/SignIn";
import Tasks from "./pages/Tasks";
import Today from "./pages/Today";

type State = { status: "loading" } | { status: "error" } | { status: "ready"; user: User | null };

// Screens from the UI/UX specification appear here as they are built.
const NAVIGATION = [
  { icon: Sun, label: "Today", path: "#/today" },
  { icon: ListChecks, label: "Tasks", path: "#/tasks" },
  { icon: NotebookPen, label: "Add note", path: "#/add" },
  { icon: CalendarDays, label: "Calendar", path: "#/calendar" },
  { icon: Cog, label: "Settings", path: "#/settings" },
];

export default function App() {
  const [state, setState] = useState<State>({ status: "loading" });
  const [hash, setHash] = useState(window.location.hash);

  useEffect(() => {
    const onChange = () => setHash(window.location.hash);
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
  const page = NAVIGATION.some((item) => item.path === hash) ? hash : "#/today";

  return (
    <div className="shell">
      <IconGradient />
      <aside>
        <a className="brand" href="#/today">
          <img src="/logo.png" alt="" width="52" height="52" />
          <strong className="wordmark">Cognify</strong>
        </a>
        <nav aria-label="Main">
          {NAVIGATION.map((item) => (
            <a key={item.path} href={item.path} aria-current={page === item.path ? "page" : undefined}>
              <Icon icon={item.icon} />
              {item.label}
            </a>
          ))}
        </nav>
        <a className="who" href="#/settings">
          <span className="avatar" aria-hidden="true">{user.name.charAt(0).toUpperCase()}</span>
          <span>
            <strong>{user.name}</strong>
            <small>{user.email}</small>
          </span>
        </a>
      </aside>
      <main key={page} className="content">
        {page === "#/add" ? (
          <AddNote />
        ) : page === "#/tasks" ? (
          <Tasks />
        ) : page === "#/calendar" ? (
          <Calendar />
        ) : page === "#/settings" ? (
          <Settings user={user} onSignedOut={() => setState({ status: "ready", user: null })} />
        ) : (
          <Today user={user} />
        )}
      </main>
    </div>
  );
}
