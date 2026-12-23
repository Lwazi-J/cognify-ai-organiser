import type { Candidate } from "../../api";

// The note being read or reviewed, and any edits to its items, so that leaving does not lose them.
const PENDING = "cognify-pending-note";
const DRAFT = "cognify-review-draft";

export type Row = Candidate & { keep: boolean; key: number };

export const pendingId = () => Number(localStorage.getItem(PENDING)) || undefined;
export const setPending = (id: number) => localStorage.setItem(PENDING, String(id));
export const saveDraft = (id: number, rows: Row[]) => localStorage.setItem(DRAFT, JSON.stringify({ id, rows }));

/** The edited rows for this note, if there are any. */
export function loadDraft(id: number): Row[] | undefined {
  const draft = JSON.parse(localStorage.getItem(DRAFT) ?? "null");
  return draft?.id === id ? draft.rows : undefined;
}

export function forgetNote() {
  localStorage.removeItem(PENDING);
  localStorage.removeItem(DRAFT);
}
