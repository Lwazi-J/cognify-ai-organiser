import { CalendarCheck, LogOut } from "lucide-react";
import { useState } from "react";
import { signOut, type User } from "../../api";
import Icon from "../../components/Icon";
import ProfileForm from "../../components/ProfileForm";
import { forgetNote } from "../add-note/draft";

export default function Settings({ user, onSignedOut }: { user: User; onSignedOut: () => void }) {
  const [saved, setSaved] = useState(false);
  const [failed, setFailed] = useState(false);

  return (
    <>
      <header className="page">
        <p className="eyebrow">Settings</p>
        <h1>Your week</h1>
      </header>
      {saved && <p role="status" className="banner good">Saved. Today is planned around these hours.</p>}
      <ProfileForm onSaved={() => setSaved(true)} />

      <section className="card line">
        <Icon icon={CalendarCheck} size={28} />
        <p>
          {user.calendar_granted ? "Google Calendar access: allowed, read only." : "Google Calendar access: not allowed."}
        </p>
        {!user.calendar_granted && <a className="ghost" href="/auth/login">Allow access</a>}
      </section>

      <section className="card line">
        <p>Signed in as {user.email}</p>
        <button type="button" className="ghost" onClick={() => signOut().then(() => { forgetNote(); onSignedOut(); }).catch(() => setFailed(true))}>
          <Icon icon={LogOut} size={18} />Sign out
        </button>
      </section>
      {failed && <p role="alert" className="notice">Sign-out did not finish. Try again.</p>}
    </>
  );
}
