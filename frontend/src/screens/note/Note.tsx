import { ArrowLeft, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { deleteNote, getNote, type Note as SavedNote } from "../../api";

export default function Note({ id }: { id: number }) {
  const [note, setNote] = useState<SavedNote>();
  const [error, setError] = useState("");

  useEffect(() => {
    getNote(id).then(setNote).catch(() => setError("This note is no longer available."));
  }, [id]);

  async function remove() {
    if (!window.confirm("Delete this note and its summary? Its tasks are kept.")) return;
    setError("");
    try {
      await deleteNote(id);
      window.location.hash = "#/ask";
    } catch (failure) {
      setError(`The note was not deleted. ${(failure as Error).message}`);
    }
  }

  return (
    <>
      <p><button type="button" className="ghost" onClick={() => window.history.back()}><ArrowLeft size={18} aria-hidden="true" />Back</button></p>
      {error && <p role="alert" className="notice">{error}</p>}
      {note && (
        <>
          <header className="page">
            <p className="eyebrow">Note written {note.written_on}</p>
            <h1>{note.title || "Untitled note"}</h1>
          </header>
          {note.summary && (
            <section className="card summary">
              <p className="label">Summary</p>
              <p>{note.summary}</p>
            </section>
          )}
          <section className="card">
            <p className="label">Original note</p>
            <pre className="original">{note.text}</pre>
          </section>
          <div className="actions">
            <span className="spacer" />
            <button type="button" className="ghost" onClick={remove}><Trash2 size={18} aria-hidden="true" />Delete note</button>
          </div>
        </>
      )}
    </>
  );
}
