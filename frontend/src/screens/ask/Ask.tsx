import { Sparkles } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { askNotes, listNotes, type Answer, type NoteSummary } from "../../api";

export default function Ask() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<Answer>();
  const [notes, setNotes] = useState<NoteSummary[]>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    listNotes().then(setNotes).catch((failure: Error) => setError(failure.message));
  }, []);

  async function ask(event?: FormEvent) {
    event?.preventDefault();
    setBusy(true);
    setError("");
    setAnswer(undefined);
    try {
      setAnswer(await askNotes(question));
    } catch (failure) {
      setError((failure as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <header className="page">
        <p className="eyebrow">Ask</p>
        <h1>What did we <span className="wordmark">agree?</span></h1>
        <p className="muted">Answers come only from your saved notes. The question and matching notes are sent to Google’s AI model.</p>
      </header>

      <form className="card ask" onSubmit={ask}>
        <input aria-label="Your question" required maxLength={500} placeholder="What did we decide about the demo?"
          value={question} onChange={(e) => setQuestion(e.target.value)} />
        <button type="submit" className="primary" disabled={busy}>
          <Sparkles size={18} aria-hidden="true" />{busy ? "Looking…" : "Ask"}
        </button>
      </form>

      {error && (
        <p role="alert" className="notice">
          {error} <button type="button" className="link" onClick={() => ask()}>Try again</button>
        </p>
      )}
      {answer && (
        <section className="card answer" role="status">
          <p>{answer.answer}</p>
          {answer.sources.length > 0 && (
            <div className="muted small">
              From:{" "}
              {answer.sources.map((source, index) => (
                <span key={source.id}>
                  {index > 0 && " · "}
                  <a href={`#/note/${source.id}`}>{source.title || "Untitled note"}, {source.written_on} ›</a>
                </span>
              ))}
            </div>
          )}
        </section>
      )}

      <h3>Your notes</h3>
      {notes?.length === 0 && <p className="muted">No saved notes yet. <a href="#/add">Add one</a>.</p>}
      <ul className="agenda">
        {notes?.map((note) => (
          <li key={note.id} className="card">
            <time>{note.written_on}</time>
            <a href={`#/note/${note.id}`}>{note.title || "Untitled note"}</a>
          </li>
        ))}
      </ul>
    </>
  );
}
