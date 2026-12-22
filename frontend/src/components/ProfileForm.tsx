import { Briefcase, GraduationCap, Layers } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { getProfile, saveProfile, type Profile } from "../api";
import Icon from "./Icon";

const KINDS = [
  { value: "student", label: "I study", icon: GraduationCap },
  { value: "employee", label: "I work", icon: Briefcase },
  { value: "both", label: "Both", icon: Layers },
] as const;
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

const DEFAULTS: Profile = {
  kind: "both", work_days: [0, 1, 2, 3, 4], work_start: "08:00", work_end: "16:30",
  sleep_hours: 8, ready_hours: 1, travel_hours: 1,
  timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
};

export default function ProfileForm({ onSaved }: { onSaved: () => void }) {
  const [profile, setProfile] = useState<Profile>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    getProfile()
      .then((saved) =>
        setProfile(saved ? {
          ...saved,
          work_days: saved.work_days.length ? saved.work_days : DEFAULTS.work_days,
          work_start: saved.work_start ?? DEFAULTS.work_start,
          work_end: saved.work_end ?? DEFAULTS.work_end,
          timezone: DEFAULTS.timezone,
        } : DEFAULTS),
      )
      .catch((failure: Error) => setError(failure.message));
  }, []);

  if (!profile) return error ? <p role="alert" className="notice">{error}</p> : <p role="status">Loading…</p>;

  const set = (change: Partial<Profile>) => setProfile({ ...profile, ...change });
  const works = profile.kind !== "student";

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await saveProfile(profile!);
      onSaved();
    } catch (failure) {
      setError((failure as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const hourField = (key: "sleep_hours" | "ready_hours" | "travel_hours", label: string, min: number, max: number) => (
    <label>
      {label}
      <input type="number" required step="0.25" min={min} max={max} value={profile[key]}
        onChange={(e) => set({ [key]: Number(e.target.value) })} />
    </label>
  );

  return (
    <form className="card stack" onSubmit={submit}>
      <fieldset className="choices">
        <legend>I am…</legend>
        {KINDS.map((kind) => (
          <label key={kind.value} className="choice">
            <input type="radio" name="kind" checked={profile.kind === kind.value} onChange={() => set({ kind: kind.value })} />
            <Icon icon={kind.icon} size={30} />
            {kind.label}
          </label>
        ))}
      </fieldset>

      {works && (
        <>
          <fieldset className="days">
            <legend>Working days</legend>
            {DAYS.map((day, index) => (
              <label key={day} className="day">
                <input type="checkbox" checked={profile.work_days.includes(index)}
                  onChange={(e) => set({
                    work_days: e.target.checked
                      ? [...profile.work_days, index]
                      : profile.work_days.filter((value) => value !== index),
                  })} />
                <span>{day}</span>
              </label>
            ))}
          </fieldset>
          <div className="fields">
            <label>Work starts
              <input type="time" required value={profile.work_start ?? ""} onChange={(e) => set({ work_start: e.target.value })} />
            </label>
            <label>Work ends
              <input type="time" required value={profile.work_end ?? ""} onChange={(e) => set({ work_end: e.target.value })} />
            </label>
          </div>
          <p className="muted small">For a night shift, give an end time earlier than the start, such as 22:00 to 06:00.</p>
        </>
      )}

      <div className="fields">
        {hourField("sleep_hours", "Sleep (hours)", 4, 12)}
        {hourField("ready_hours", "Getting ready (hours)", 0, 4)}
        {works && hourField("travel_hours", "Getting home after a night shift (hours)", 0, 4)}
      </div>

      {error && <p role="alert" className="notice">{error}</p>}
      <div className="actions">
        <span className="spacer" />
        <button type="submit" className="primary" disabled={busy}>{busy ? "Saving…" : "Save my week"}</button>
      </div>
    </form>
  );
}
