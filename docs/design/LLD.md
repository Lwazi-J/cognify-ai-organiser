# Cognify Low Level Design

Version 1.7

**Status:** Signed off

## 1. Introduction

This document is the reference for implementing Cognify in the `cognify-ai-organiser` repository: a React and TypeScript web app built with Vite, a Python API built with FastAPI, and a SQLite database. It depends on Google sign-in, the Google Calendar API and the Gemini API. Business requirements and architecture are in the BRS and HLD.

### 1.1 Repository layout

```
cognify-ai-organiser/
├── .github/workflows/ci.yml   lint, tests and web build
├── backend/
│   ├── app/
│   │   ├── main.py            app, request ID, errors, serves the built web app
│   │   ├── planner.py         ranking, free time, bedtime, placing (no I/O)
│   │   ├── api/               notes, tasks, imports, calendar, plan, profile, questions
│   │   ├── services/          notes, tasks, imports, calendar, commitments, plan, profile, search, ask
│   │   ├── schemas/           request bodies and the model's reply shapes
│   │   ├── core/              config, errors, setup_env, auth (sign-in, session, current user)
│   │   ├── db/                database.py: connection and schema
│   │   └── llm/               client.py: model client
│   ├── scripts/               run_samples.py
│   ├── tests/                 unit/, integration/, e2e/
│   ├── requirements/          base.txt, dev.txt, e2e.txt
│   └── pyproject.toml         lint and test settings
├── frontend/
│   ├── src/
│   │   ├── app/               App.tsx, sidebar resizer, theme switch
│   │   ├── screens/           sign-in, today, week, tasks, add-note, ask, note, calendar, settings
│   │   ├── components/        Icon, ProfileForm
│   │   ├── api/               client, account, calendar, notes, plan, tasks
│   │   ├── lib/               dates
│   │   └── styles/            tokens, base, controls; index.css sets the order
│   └── package.json
├── samples/
│   ├── notes/                 three invented note sets and what the model returned
│   └── calendar/              .ics file, class timetable, exam timetable image
├── docs/
│   ├── requirements/          BRS.md
│   ├── design/                UIUX.md, HLD.md, LLD.md
│   └── ai/                    ai-log.md
├── .env.example
└── README.md
```

### 1.2 Settings

| # | Variable | Purpose |
|---|---|---|
| 1 | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Google sign-in |
| 2 | `SESSION_SECRET` | Signs the session cookie |
| 3 | `TOKEN_KEY` | Encrypts stored Google tokens |
| 4 | `GEMINI_API_KEY`, `LLM_MODEL` | Model access and model name |
| 5 | `DATABASE_PATH` | SQLite file, default `cognify.db` |
| 6 | `BASE_URL` | Used to build the sign-in return address |

`.env.example` lists the names without values. `.env` and `*.db` are ignored by Git.

## 2. User Stories

| US # | Epic | User Story | Test Scenario(s) |
|---|---|---|---|
| 1.1 | 1 | Paste notes | `test_unsupported_date_and_owner_are_cleared`, `test_failed_extraction_keeps_note` |
| 1.2 | 1 | Review items | `test_only_confirmed_items_become_tasks` |
| 1.3 | 1 | Google events | `test_refresh_is_idempotent_and_removes_deleted` |
| 1.4 | 1 | Timetables | `test_entry_without_date_is_rejected`, `test_exam_creates_task` |
| 1.5 | 1 | Sign in | `test_user_cannot_read_other_users_rows`, `test_declined_calendar_still_signs_in` |
| 1.6 | 1 | Calendar file | `test_reimport_adds_nothing`, `test_refresh_keeps_file_events` |
| 1.7 | 1 | Remove an import | `test_removing_an_import_takes_only_what_it_added`, `test_another_user_cannot_remove_an_import` |
| 2.1 | 2 | One list | `test_overdue_is_derived` |
| 2.2 | 2 | Groups | `test_rename_moves_all_tasks` |
| 2.3 | 2 | Source note | `test_source_link_absent_after_delete` |
| 2.4 | 2 | Ask | `test_answer_without_valid_source_is_not_found` |
| 2.5 | 2 | Add or edit task | `test_missing_estimate_is_one_hour_and_flagged` |
| 2.6 | 2 | Delete note | `test_delete_note_keeps_tasks` |
| 3.1 | 3 | Today plan | `test_order_is_stable`, `test_overdue_ranks_first` |
| 3.2 | 3 | Bedtime | `test_0800_class_gives_2300`, `test_late_first_commitment_keeps_2300`, `test_night_shift_sleeps_on_arrival_home` |
| 3.3 | 3 | Profile | `test_study_tasks_avoid_working_hours` |
| 3.4 | 3 | Week | `test_unplaced_tasks_are_listed` |

## 3. Component Diagram

```mermaid
flowchart LR
    UI["«Web app» cognify-web"] -->|"1 REST /v1"| R["«Module» api"]
    R -->|"2 current user"| AU["«Module» auth"]
    R -->|"3 call"| S["«Module» services"]
    R -->|"4 plan"| PL["«Module» planner"]
    S -->|"5 rank inputs"| DB[("«SQLite» cognify-db")]
    R -->|"6 load for plan"| DB
    S -->|"7 generate"| LM["«Module» llm"]
    AU -->|"8 OAuth"| G[["«SaaS» Google sign-in"]]
    S -->|"9 events.list"| C[["«SaaS» Google Calendar"]]
    LM -->|"10 generate"| AI[["«SaaS» Gemini API"]]
    classDef own fill:#e0e7ff,stroke:#4338ca,color:#1f2937
    classDef ext fill:#fef3c7,stroke:#92400e,color:#1f2937
    class UI,R,AU,S,PL,DB,LM own
    class G,C,AI ext
```

`planner` takes tasks, commitments, profile and the current time as arguments and returns a plan. It reads nothing itself, so every planning rule is tested without a database or network.

### 3.1 Data model

Every table except `users` has `user_id`. Times are stored in UTC and shown in the profile's time zone.

| # | Table | Columns |
|---|---|---|
| 1 | `users` | `id`, `google_sub` (unique), `email`, `name` |
| 2 | `profiles` | `user_id`, `kind` (student, employee, both), `work_days`, `work_start`, `work_end`, `sleep_hours` (8), `ready_hours` (1), `travel_hours` (1), `timezone` |
| 3 | `google_tokens` | `user_id`, `refresh_token_enc`, `calendar_granted`, `last_read_at` |
| 4 | `notes` | `id`, `text`, `written_on`, `title`, `summary`, `status`, `candidates_json`, `error` (null), `embedding` (null), `created_at` |
| 5 | `tasks` | `id`, `title`, `owner`, `is_mine`, `category` (work, study), `group_name`, `due_at`, `due_phrase`, `priority` (high, medium, low), `estimate_hours` (null), `status` (open, done), `completed_at` (null), `source` (note, exam, typed), `note_id` (null), `import_id` (null), `created_at` |
| 6 | `commitments` | `id`, `title`, `starts_at`, `ends_at`, `all_day`, `kind` (event, class, exam), `source` (google, file), `group_name`, `import_id` (null) |
| 7 | `imports` | `id`, `type` (calendar, class, exam), `status` (preview, imported, discarded), `entries_json` |
| 8 | `notes_fts` | SQLite FTS5 index over `notes.title` and `notes.text`, kept by triggers |

`commitments` has a unique index on (`user_id`, `source`, `title`, `starts_at`, `ends_at`). Reads collapse rows that differ only by `source`, so an event from both sources shows once. `notes.id` is referenced by `tasks.note_id` with `ON DELETE SET NULL`; a task with `source = note` and no `note_id` shows "This note is no longer available".

At start-up, a database made before `import_id` existed gains the column; its earlier rows stay empty there.

### 3.2 Model contracts

The model is `gemini-3.5-flash-lite` unless `LLM_MODEL` names another. Each request has a 30-second timeout and one retry. It is called through the Interactions API with a response schema and `store=False`. Its reply is validated with Pydantic; an invalid reply is retried once and then treated as a failure.

| # | Call | Input | Output |
|---|---|---|---|
| 1 | Extract note | Note text, date written, user's name | `title`, `summary`, `items[]`: `title`, `source_quote`, `owner`, `owner_phrase`, `due_date`, `due_phrase`, `category`, `group_name` |
| 2 | Read timetable | Text, or the PDF or image itself, and the type | `entries[]`: `title`, `date` or `weekday`, `start`, `end`, `group_name` |
| 3 | Answer | Up to 5 notes with ids and dates, then the question | `answer`, `note_ids[]`, `found` |
| 4 | Embed (`gemini-embedding-2`, 15-second timeout) | A note with its title, or a question, each with the task prefix | 768 numbers |

Server checks:

1. `due_date` is kept only if `due_phrase` occurs in the note; `owner` only if `owner_phrase` occurs in it. First-person wording maps to "Me". In a transcript, a first-person quote said by exactly one named speaker gives that speaker as the owner.
2. `is_mine` is true when the owner is "Me" or the user's name. An item with no owner is offered as the user's own and can be unticked.
3. A timetable entry lacking a date or weekday, or a time, is flagged and cannot be confirmed until filled.
4. A weekly class entry is expanded until the "repeat until" date the user gives.
5. `source_line` is the line of the note holding `source_quote` (the sentence, if the line is over 160 characters); it is empty if the quote is not in the note. It is shown during review and not stored with the task.
6. An answer is shown only if `found` is true and every id in `note_ids` was supplied; otherwise "Not found in your notes".

### 3.3 Planning rules

**Ranking.** Input: open tasks with `is_mine`. Sort key: band, priority, `due_at` (empty last), `created_at`, `id`.

| # | Band | Test |
|---|---|---|
| 0 | Overdue | `due_at` < now |
| 1 | Due today | due date is today |
| 2 | Soon | due within 2 days, or an exam commitment with the same `group_name` within 7 days |
| 3 | Later | any other due date |
| 4 | No date | no `due_at` |

**Bedtime.** `wake = min(07:00, first_commitment_tomorrow - ready_hours)`; `bed = wake - sleep_hours`. Working hours count as a commitment on working days. All-day events are ignored. With no commitment the bedtime is labelled as a default.

**Night shift.** When working hours cross midnight, on the day the shift ends `bed = shift_end + travel_hours` and `wake = bed + sleep_hours`, replacing the bedtime rule above. The free window runs from wake to the next shift start less `ready_hours`, or to the normal bedtime on a day with no further shift. A commitment overlapping bed to wake is returned as a clash and the sleep time is kept.

**Free time.** For each day, the window runs from wake to bedtime. Timed commitments are subtracted. For `employee` and `both`, work tasks may use only working hours and study tasks only time outside them. For `student`, all free time is available. Working hours that cross midnight are split into two intervals.

**Placing.** In rank order, each task takes the earliest free time before its due time; an overdue task may take any time. A task may be split across intervals. `estimate_hours` empty counts as 1 and is labelled. A task with hours left over is listed as not fitting.

**Breaks.** After 90 minutes on tasks without a gap, 10 minutes are left empty. The run carries from one task to the next.

**Second try.** If a task with a due date (and not overdue) does not fit, the tasks are placed again in due-date order, undated last. That result is used only if it fits another due task and drops none that fitted. The ranked list shown does not change.

The getting-ready time before a shift, and the travel time after a night shift, are not offered as free time. Work time includes a night shift that falls inside the plan. A work task with no work time before the next sleep is marked as waiting for work hours. The screen puts forward the task that can be started soonest and lists the rest in rank order.

The Today plan covers from now, or from waking, to the next sleep. `GET /v1/plan/week?offset=N` (-52 to 8) returns Monday to Sunday, N weeks from this one. Tasks are placed from now to the end of the shown week, so none is placed twice. Days already gone show commitments, and each day lists the tasks finished on it in the user's time zone (`completed_at`).

### 3.4 API details

Errors have the shape `{ "error": { "code", "message", "field", "request_id" } }`.

| # | Status | When |
|---|---|---|
| 1 | 400 | Empty note, note over 2,000 words, unreadable file |
| 2 | 401 | No session, or signed out |
| 3 | 403 | Calendar permission missing or ended |
| 4 | 404 | Not found, including another user's record |
| 5 | 409 | Confirming a note or import twice; reading a note already being read |
| 6 | 413 | Upload over 5 MB |
| 7 | 422 | Invalid field |
| 8 | 502 | Model or Google failure (a note's model failure is reported by its reading status) |

Writes require the header `X-Cognify: 1`.

## 4. Sequence Diagram

| # | User intent | Entry point | Signal path | Outcome | Feedback |
|---|---|---|---|---|---|
| 1 | Sign in | GET /auth/login | web, auth, Google | session | app opens |
| 2 | Capture a note | POST /v1/notes | route, notes, llm | candidates | review table |
| 3 | Refresh calendar | POST /v1/calendar/refresh | route, calendar, Google | commitments | time read |
| 4 | See the day | GET /v1/plan/today | route, database, planner | plan | Today screen |

### 4.1 Sign in

```mermaid
sequenceDiagram
    participant U as User
    participant A as auth
    participant G as Google
    participant D as cognify-db
    U->>A: GET /auth/login
    A-->>U: redirect with state and PKCE
    U->>G: sign in and consent
    G-->>A: GET /auth/callback with code
    alt cancelled or state mismatch
        A-->>U: Sign in page with message
    else accepted
        A->>G: exchange code
        G-->>A: identity, tokens, granted scopes
        A->>D: upsert user and encrypted token
        A-->>U: session cookie, open app
    end
```

Scopes: `openid`, `email`, `profile`, `https://www.googleapis.com/auth/calendar.events.readonly`, with offline access. If the calendar scope is not granted, `calendar_granted` is false and the Calendar screen offers to connect.

### 4.2 Capture a note

```mermaid
sequenceDiagram
    participant W as cognify-web
    participant N as notes service
    participant D as cognify-db
    participant L as llm
    W->>N: POST /v1/notes
    N->>D: save RECEIVED
    N-->>W: 202 note id
    N->>L: extract (after the reply)
    alt model fails or reply invalid twice
        N->>D: set FAILED with a message
    else success
        N->>N: clear unsupported owners and dates
        N->>D: set EXTRACTED with candidates
    end
    loop every 1.5 s while RECEIVED
        W->>N: GET /v1/notes/{id}/reading
        N-->>W: status, and candidates or message
    end
    W->>N: POST /v1/notes/{id}/confirm
    N->>D: insert tasks, set CONFIRMED (one transaction)
    N-->>W: 201 tasks
```

At start-up, a note still RECEIVED is set to FAILED, as its reading was cut off. A note cannot be read twice at once (409). The page remembers the pending note's id, so leaving or reloading does not lose it. Edits to the review items are kept in the browser's local storage, keyed by the note id, until they are saved or discarded or the user signs out.

### 4.3 Refresh calendar

```mermaid
sequenceDiagram
    participant W as cognify-web
    participant C as calendar service
    participant G as Google Calendar
    participant D as cognify-db
    W->>C: POST /v1/calendar/refresh
    alt permission missing or revoked
        C-->>W: 403 reconnect
    else permitted
        C->>G: events.list, singleEvents, 60 days back to 60 days ahead, all pages
        alt request fails
            C-->>W: 502, stored events kept
        else success
            C->>D: replace Google events in the range (one transaction)
            C-->>W: 200 counts and time read
        end
    end
```

The web app requests a refresh when it opens and the last read is over 15 minutes old.

### 4.4 Today plan

```mermaid
sequenceDiagram
    participant W as cognify-web
    participant R as plan route
    participant D as cognify-db
    participant P as planner
    W->>R: GET /v1/plan/today
    R->>D: profile, open tasks, commitments
    alt no profile
        R-->>W: 409 set up first
    else ready
        R->>P: plan(tasks, commitments, profile, now)
        P-->>R: ranked tasks, reasons, bedtime, unplaced
        R-->>W: 200 plan
    end
```

### 4.5 Imports and questions

| # | Flow | Steps | Failure |
|---|---|---|---|
| 1 | Calendar file | Parse with `icalendar`, expand repeats to 60 days, save preview, insert on confirm, ignoring duplicates | 400 naming accepted types |
| 2 | Timetable | CSV and text are sent as text; PDF, JPG and PNG are sent as files to the model (call 2); preview, confirm; each exam also inserts a study task | 400 for other types or if no entries are found; 502 if the model fails |
| 3 | Remove an import | `DELETE /v1/imports/{id}` deletes the commitments and exam tasks carrying its `import_id` and marks it discarded; `GET /v1/calendar` lists file entries with no `import_id` as one "earlier" item with id 0, and lists the imports that still have entries | 404 if it is not the user's or was not imported |
| 4 | Question | Rank the user's notes by embedding (notes without one get it, 20 at a time) and by FTS5, take up to 5 in turn from each, model call 3, check ids | Without embeddings, words only; no notes returns "Not found"; 502 if the answer call fails |

## 5. Messaging and notifications

Not applicable: the component sends no notifications.

## 6. NFRs

| Stats | Value |
|---|---|
| Time To First Token (TTFT) | Not applicable: not streamed |
| Time To Last Token (TTLT) | 30 seconds; model calls time out at 30 seconds |
| GenAI Conversation duration | Not applicable |
| Max Backend API Response times | 2 seconds, excluding model and Google calls |
| Expected Monthly Customers | Up to 100 |
| Max Tokens per conversation | Note input up to 2,000 words |
| Monthly cost estimate | Zero on free tiers |
| Response times per API | 2 seconds for tasks and plans |

## 7. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Invented owner or date | Phrase checks and user confirmation |
| Instructions hidden in a note | No tools; schema validation; text shown as text, never as HTML |
| Free tier limits | One retry, then a clear message; the note is kept |
| Lost or changed `TOKEN_KEY` | User signs in again; no other data is affected |
| Planner errors | Pure functions with unit tests |

## 8. Tagging

### 8.1. Company Specific Tags

Not applicable: no cloud resources.

### 8.2. Cost Saving Guidelines

Use free tiers and call the model only on a user action.

### 8.3. Monitoring

Each request logs its ID, path, status and duration. Model calls log model name, duration and outcome. Note text, tokens and keys are never logged.

### 8.4. Troubleshooting Playbook

#### 8.4.1. Slow/Lost transaction tracing

Search the log for the request ID shown in the error message.

#### 8.4.2. Business Error Handling

Returned to the user as 4xx; logged only in debug mode.

#### 8.4.3. Technical Error Handling

| # | Symptom | Check |
|---|---|---|
| 1 | Sign-in fails | The address is a listed test user; the return address matches `BASE_URL` |
| 2 | Calendar stops after a week | Testing status ends authorisation; sign in again |
| 3 | Notes fail to read | `GEMINI_API_KEY`, `LLM_MODEL`, free-tier limit |

#### 8.4.4. Disaster Recovery

The component is stateful. Copy the database file to back it up.

## 9. Security

- OAuth authorisation code flow with state and PKCE.
- Session in a signed, HttpOnly, SameSite=Lax cookie, Secure outside localhost.
- `X-Cognify` header required on writes.
- Every query takes the user ID from the session, never from the request.
- Refresh tokens encrypted with Fernet; access tokens are not stored.
- Uploads checked for size and type and parsed in memory.

## 10. Signoff

| Signatory name | Role | Feedback | Status |
|---|---|---|---|
| Owner | Product Owner | Signed off in session, 2026-12-22 | **Approved** |

## 11. TBC (To be confirmed)

None.

## 12. Definition of Terms

| Term | Definition |
|---|---|
| API | Application Programming Interface |
| FTS5 | SQLite's full-text search |
| OAuth | The protocol by which Google grants access |
| PKCE | An extra check that protects the sign-in exchange |
| TBC | To be confirmed |

## 13. Appendices

### 13.1 Build order

| # | Step | Stories |
|---|---|---|
| 1 | Skeleton, database, Google sign-in | 1.5 |
| 2 | Note capture, review, task list, typed tasks | 1.1, 1.2, 2.1, 2.5 |
| 3 | Planner with tests, profile, Today plan, bedtime | 3.3, 3.1, 3.2 |
| 4 | Calendar file, Google events, timetables | 1.6, 1.3, 1.4 |
| 5 | Sample notes and README | |
| 6 | Groups, source note, delete note, week, questions | 2.2, 2.3, 2.6, 3.4, 2.4 |

## 14. References

1. HLD — Cognify High Level Design
2. BRS — Cognify Business Requirements Specification

---

## Appendix — Document History

| Date | Version | Change (ideally two sentences, at most three) | Commit |
|---|---|---|---|
| 2026-12-22 | 1.0 | First draft. | c673cbf |
| 2026-12-22 | 1.1 | Updated to match the build: the model and its timeout, the planner rules, the transcript owner check and the folder layout. | 9fcdec5 |
| 2026-12-23 | 1.2 | Added removing an import. | Remove-import commit |
| 2026-12-23 | 1.3 | Added the source line in review. | Phase 3 commit |
| 2026-12-23 | 1.4 | The week plan takes a week offset. | Phase 2 commit |
| 2026-12-23 | 1.5 | Notes are read in the background. | Phase 4 commit |
| 2026-12-23 | 1.6 | Added search by meaning. | Phase 5 commit |
| 2026-12-23 | 1.7 | Added browser tests in `backend/e2e`, run by CI. The app's own sign-in runs, with Google's ends replaced; there is no test sign-in. | Phase 6 commit |
| 2026-12-23 | 1.8 | Reorganised folders: screens, server packages, test kinds, documents and samples. No change in behaviour. | Restructure commits |
| 2026-12-23 | 1.9 | Past weeks: finished tasks are recorded and shown; Google is read 60 days back and older events are kept. | Past-weeks commit |
| 2026-12-23 | 1.10 | Entries saved before imports were recorded can be removed. | Earlier-imports commit |
| 2026-12-23 | 1.11 | Edits on the review screen are kept until saved, discarded or sign-out. | Review-edits commit |
| 2026-12-23 | 1.12 | The planner adds breaks and tries due-date order when a due task does not fit. | Planner commit |
| 2026-12-23 | 1.13 | Browser tests cover every screen and setting. | Browser-tests commit |
| 2026-12-23 | 1.14 | The Calendar screen draws month, class week and exam views. `GET /v1/calendar/entries?from=&to=` returns the entries touching those days (at most 63), and `GET /v1/calendar` adds `next`, the date of the next class and exam. | Calendar-views commit |
| 2026-12-23 | 1.15 | The Week screen is a time grid, sharing `components/Timetable.tsx` with the class timetable. No server change. | Week-grid commit |
| 2026-12-23 | 1.16 | Tasks are shown in four boxes (due within seven days or not, high priority or not), worked out in the browser. Grid entries have a details card (`components/useDetails.tsx`). No server change. | Tasks-grid commit |
| 2026-12-23 | 1.17 | Today shows the queue as cards and the remaining time as a grid. `components/dayColumn.ts` is shared with Week. No server change. | Today-grid commit |
