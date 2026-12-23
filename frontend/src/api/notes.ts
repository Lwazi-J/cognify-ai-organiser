import { send } from "./client";
import type { Task, TaskFields } from "./tasks";

export type Candidate = TaskFields & {
  owner: string | null;
  is_mine: boolean;
  due_phrase: string | null;
  // Shown during review only; not stored. Null when the quote was not found in the note.
  source_line?: string | null;
};
export type ReadNote = { id: number; title: string; summary: string; items: Candidate[] };
export type Reading = ReadNote & {
  status: "received" | "extracted" | "failed" | "confirmed";
  text: string;
  written_on: string;
  error: string | null;
};

export type NoteSummary = { id: number; title: string; written_on: string; summary: string };
export type Note = NoteSummary & { text: string };
export type Answer = { found: boolean; answer: string; sources: Omit<NoteSummary, "summary">[] };

export const readNote = (text: string, written_on: string) =>
  send<{ id: number }>("POST", "/v1/notes", { text, written_on });
export const retryNote = (id: number) => send<{ id: number }>("POST", `/v1/notes/${id}/extract`);
export const getReading = (id: number) => send<Reading>("GET", `/v1/notes/${id}/reading`);
export const confirmNote = (id: number, items: Candidate[]) =>
  send<Task[]>("POST", `/v1/notes/${id}/confirm`, { items });
export const listNotes = () => send<NoteSummary[]>("GET", "/v1/notes");
export const getNote = (id: number) => send<Note>("GET", `/v1/notes/${id}`);
export const deleteNote = (id: number) => send<void>("DELETE", `/v1/notes/${id}`);
export const askNotes = (question: string) => send<Answer>("POST", "/v1/questions", { question });
