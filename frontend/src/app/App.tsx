import { CalendarDays, CalendarRange, Ellipsis, ListChecks, MessageCircleQuestion, NotebookPen, Settings as Cog, Sun } from "lucide-react";
import { useEffect, useState } from "react";
import { fetchMe, type User } from "../api";
import Icon, { IconGradient } from "../components/Icon";
import SidebarResizer from "./SidebarResizer";
import ThemeToggle from "./ThemeToggle";
import AddNote from "../screens/add-note/AddNote";
import Ask from "../screens/ask/Ask";
import Calendar from "../screens/calendar/Calendar";
import Note from "../screens/note/Note";
import Settings from "../screens/settings/Settings";
import SignIn from "../screens/sign-in/SignIn";
import Tasks from "../screens/tasks/Tasks";
import Today from "../screens/today/Today";
import Week from "../screens/week/Week";

type State = { status: "loading" } | { status: "error" } | { status: "ready"; user: User | null };

// `extra` screens sit behind "More" on a phone.
const NAVIGATION = [
  { icon: Sun, label: "Today", path: "#/today" },
  { icon: CalendarRange, label: "Week", path: "#/week", extra: true },
  { icon: ListChecks, label: "Tasks", path: "#/tasks" },
  { icon: NotebookPen, label: "Add note", path: "#/add" },
  { icon: MessageCircleQuestion, label: "Ask", path: "#/ask", extra: true },
  { icon: CalendarDays, label: "Calendar", path: "#/calendar", extra: true },
  { icon: Cog, label: "Settings", path: "#/settings", extra: true },
];

export default function App() {
  const [state, setState] = useState<State>({ status: "loading" });
  const [hash, setHash] = useState(window.location.hash);
  const [more, setMore] = useState(false);

  useEffect(() => {
    const onChange = () => {
      setHash(window.location.hash);
      setMore(false);
    };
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
        <div className="corner">
          <ThemeToggle />
        </div>
        <SignIn />
      </>
    );
  }

  const { user } = state;
  const noteId = Number(/^#\/note\/(\d+)$/.exec(hash)?.[1]);
  const page = noteId || NAVIGATION.some((item) => item.path === hash) ? hash : "#/today";

  return (
    <div className="shell">
      <IconGradient />
      <aside>
        <SidebarResizer />
        <a className="brand" href="#/today">
          <img src="/logo.png" alt="" width="52" height="52" />
          <strong className="wordmark">Cognify</strong>
        </a>
        <nav aria-label="Main" className={more ? "open" : undefined}>
          {NAVIGATION.map((item) => (
            <a key={item.path} href={item.path} className={item.extra ? "extra" : undefined}
              aria-current={page === item.path ? "page" : undefined}>
              <Icon icon={item.icon} />
              {item.label}
            </a>
          ))}
          <button type="button" className="more" aria-expanded={more} onClick={() => setMore(!more)}>
            <Icon icon={Ellipsis} />
            More
          </button>
        </nav>
        <ThemeToggle />
        <a className="who" href="#/settings">
          <span className="avatar" aria-hidden="true">{user.name.charAt(0).toUpperCase()}</span>
          <span>
            <strong>{user.name}</strong>
            <small>{user.email}</small>
          </span>
        </a>
      </aside>
      <main key={page} className="content">
        {noteId ? (
          <Note id={noteId} />
        ) : page === "#/week" ? (
          <Week />
        ) : page === "#/ask" ? (
          <Ask />
        ) : page === "#/add" ? (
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
