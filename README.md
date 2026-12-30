# Cognify

An AI organiser for people who study, work or both. It runs locally in your browser.

You paste messy notes, such as meeting notes, a study group chat or a transcript. Cognify returns a short summary and the action items, with an owner and due date where the note gives them. After you check them, they join one task list, and a **Today** screen says what to do first, why, and when to go to bed.

Built as the mini project for The Innoverse's Junior Developer role.

**[Watch the demo video](https://youtu.be/aeK8wTBw16E)** (under 3 minutes, invented data).

## The problem

Deadlines are missed, it is unclear what to do first, and what was agreed gets forgotten, because tasks are spread across meetings, chats, timetables and calendars. Cognify puts them in one place and turns them into a plan for the day.

## How it works

```
messy note → Gemini reads it → server checks it → you review → task list → Today and Week plans
                                                                  ↑
                                   Google Calendar, .ics files and timetables
```

1. **You add a note** (up to 2,000 words) and the date it was written, so that words like "tomorrow" can be dated.
2. **The model reads it** (Gemini, `gemini-3.5-flash-lite`) and replies in a fixed shape: title, summary and action items. For each action, owner and date it must quote the words it relied on. This happens in the background, so you can use other screens while you wait.
3. **The server checks the quotes.** If the note does not contain them, the owner or date is cleared.
4. **You review.** Each item shows the line of your note it came from. You can edit or untick any item, and your edits are still there if you leave the screen. Nothing becomes a task until you confirm.
5. **Code, not the model, makes the plan.** Tasks are ranked: overdue, due today, due soon (or an exam in that module within a week), later, then undated. Each takes the earliest free time before it is due, around work hours and bookings, with a 10 minute break after 90 minutes on tasks. If a due task does not fit, the planner also tries due-date order, and uses it only if that fits it without dropping another. A task with no time estimate counts as one hour.
6. **Bedtime** is worked out from tomorrow's first commitment (or a 07:00 wake-up), less your sleep and getting-ready time. Night shifts are handled.
7. **Ask** finds notes by meaning as well as by words: each note gets an embedding (`gemini-embedding-2`), stored in your database. The closest notes go to the model, which may answer only from them.

## What you can do

| Screen | What it does |
|---|---|
| Today | What to do first with a reason, the rest of the queue as numbered cards, the time still left as a grid and a suggested bedtime |
| Add note | Summary and action items from pasted text |
| Tasks | All tasks in four boxes by how soon they are due and their priority (Do now, Plan it, Fit it in, Can wait), or a box per module or project; due date, priority and done; tasks can also be typed in |
| Week | Monday to Sunday as a time grid with work hours shaded: bookings, placed and finished tasks, free hours and what will not fit; arrows move to other weeks |
| Ask | Questions about past notes, in your own words, answered with the notes named; notes can be opened or deleted |
| Calendar | A month calendar of everything booked, a weekly class timetable and an exam calendar. Reads Google Calendar (read only), imports `.ics` files, and reads class and exam timetables from a PDF, photo, CSV or pasted text; an exam becomes a task; an import can be removed. Hovering or tapping an event shows its details, here and on Week |
| Settings | Student, employee or both; working hours; sleep, getting-ready and travel time |

Dark and light themes, on desktop and phone widths.

## Run it locally

You need:

- Python 3.13
- Node 22
- Git
- A Google account
- A free [Gemini API key](https://aistudio.google.com/apikey)

### 1. Get the code and install

Windows PowerShell:

```powershell
git clone https://github.com/Lwazi-J/cognify-ai-organiser.git
cd cognify-ai-organiser\backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements\base.txt
.\.venv\Scripts\python -m app.core.setup_env
cd ..\frontend
npm ci
npm run build
```

macOS or Linux: the same steps, with `/` in paths and `.venv/bin/python` in place of `.\.venv\Scripts\python`.

`app.core.setup_env` creates `backend/.env` with fresh session and encryption secrets.

### 2. Create a Google sign-in client

In the [Google Cloud console](https://console.cloud.google.com/):

1. Create a project, and under **APIs & Services** enable the **Google Calendar API**.
2. Under **Google Auth Platform**, set up the consent screen with audience **External**, leave it in **Testing**, and add your own Google address as a test user.
3. Under **Data access**, add the scope `https://www.googleapis.com/auth/calendar.events.readonly`.
4. Under **Clients**, create a **Web application** client with the redirect address `http://localhost:8000/auth/callback`.

### 3. Add the keys

Open `backend/.env` and fill in `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` and `GEMINI_API_KEY`. The file is ignored by Git.

### 4. Start

```powershell
cd ..\backend
.\.venv\Scripts\python -m uvicorn app.main:create_app --factory --port 8000
```

Open <http://localhost:8000> and sign in. Google warns that the app is not verified, because it is in Testing. Then choose student, employee or both, and your hours. Press `Ctrl+C` to stop.

| If you see | Do this |
|---|---|
| "Google sign-in is not set up" | Fill in the two Google values in `backend/.env` and restart |
| The page does not load | Check that the start command is still running |
| A redirect address error from Google | Use `localhost:8000`, exactly as in step 2 |

### Tests

```powershell
cd backend
.\.venv\Scripts\python -m pip install -r requirements\dev.txt
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m ruff format --check .
```

The tests use stand-ins for Google and the model, so they need no keys or network. GitHub Actions runs the lint, both sets of tests and the web build on every push.

Browser tests of every screen and setting run the real app in a browser, with the same stand-ins. Build the web app first (`npm run build`), then from `backend/`:

```powershell
.\.venv\Scripts\python -m pip install -r requirements\e2e.txt
.\.venv\Scripts\python -m playwright install chromium
.\.venv\Scripts\python -m pytest tests\e2e -q
```

## Tested on three sets of notes

| Sample | What it is |
|---|---|
| [Team stand-up](samples/notes/1-team-standup.txt) | Short work notes |
| [Study group chat](samples/notes/2-study-group.txt) | Chat messages about an assignment |
| [Meeting transcript](samples/notes/3-meeting-transcript.txt) | A transcript with an instruction planted in it |

[`samples/notes/results.md`](samples/notes/results.md) is what the real model returned after the server's checks. To try one, paste it under **Add note** and set "Written on" to the date in that file. To run all three again, from `backend/`: `.\.venv\Scripts\python -m scripts.run_samples`.

What they showed:

- No owner or date was made up, and the planted instruction was not obeyed.
- The model is not the same on every run. "End of January" was read as a date on one run and left empty on others, which is why you review before saving.
- Most replies took under 10 seconds; some took over 40.

`samples/calendar/` has an invented [exam timetable](samples/calendar/exam-timetable.png) with one end time deliberately unreadable, a [class timetable](samples/calendar/class-timetable.csv) and a [calendar file](samples/calendar/work-meetings.ics) (January 2027 events; only the next 60 days are imported). The real model read both timetables and left the unreadable time empty.

## Decisions, and why

| Decision | Why |
|---|---|
| Review before saving | A model can misread a note, and a wrong deadline is worse than none |
| The server checks every owner and date against the note's own words | A prompt asking the model not to guess is not a guarantee |
| Ranking and bedtime are fixed rules | The same tasks give the same order, each reason can be explained, and it can be tested without a network |
| Bedtime never moves to fit more work | A plan that only works by cutting sleep is not a plan |
| Google sign-in, read-only calendar scope | One account for identity and calendar, with no passwords to store |
| Python (FastAPI), React and SQLite | Small enough for one person to run; no cloud setup needed |
| Runs locally, not deployed | The brief accepts clear local steps, and the database stays on your machine |
| Note text is data to the model, which has no tools | An instruction hidden in a note has nothing to act on |
| No sign-in bypass for testing | A bypass is easy to ship by mistake. The cost is that running it needs your own Google client |

## How AI was used

**In the product:** Gemini summarises notes, picks out action items, reads timetables and answers questions about past notes. It does not rank tasks or set bedtime.

**To build it:** I used Claude Code. I set the direction and made the product calls: centring it on work and study, adding a Today plan with a bedtime, planning differently for students and employees, dropping a university portal integration, keeping it local, and asking for a redesign when the first interface was dull. The AI drafted the design documents, wrote the code and tests, and ran the checks. I set up the Google and Gemini accounts and approved each phase before it was committed.

**How its work was checked:** server tests, lint and a web build; the sample notes run through the real model; and screens checked in a browser. The running record is in [`docs/ai/ai-log.md`](docs/ai/ai-log.md).

## One place the AI got it wrong

The server keeps an owner only if the words quoted from the note support it. The AI wrote that check to look for the person's name inside the quote. In a transcript the name is the speaker label at the start of the line, so for `Priya: ... I'll review it` the check removed a correct owner, and Priya's task became the user's.

The tests passed, because they only used the sentence shapes the AI had in mind. Running the sample notes through the real model showed it. The check now reads speaker labels, and counts a first-person quote only when one speaker said it. The first version of that fix then read the heading `Stand-up:` as a person; an existing test caught that.

A smaller one: with search by meaning, a reworded question was answered "Not found" even though the right note was sent. The same note was found when it came first. Putting the question after the notes fixed it, which I could only see by running real questions.

## What does not work yet

- A past week shows bookings and finished tasks. Tasks finished before this was recorded do not appear, and Google events go back only 60 days from the first time the calendar was read.
- The planner tries only two orders, so another arrangement might fit more. Breaks are fixed at 10 minutes after 90, and you cannot change them.
- Declined events are tested with a stand-in only. Adding, deleting, all-day and repeating events were also checked by hand with a real Google Calendar.
- The browser tests run in one browser engine (Chromium), mostly at desktop width.

## What I would improve

- Check declined events against a real Google Calendar.
- Let you set the length of breaks and of a stretch of work.
- Read notes in a separate job queue, so the app could serve more than one person well.

## Privacy and security

- Keys and secrets live in `backend/.env`, which is not committed.
- Google refresh tokens are encrypted before they are stored.
- Every database query is limited to the signed-in user, and tests check that one user cannot read another's records.
- Cognify only reads your Google Calendar. It never changes it.
- Notes, uploaded timetables and questions are sent to Google's Gemini API. On the free tier Google may use them to improve its products, so do not paste anything confidential. Cognify asks the API not to store requests.

## Project layout

```
backend/app/         API: api → services → db
  api/               the web routes, one file per subject
  services/          what the app does
  schemas/           request bodies and the model's reply shapes
  core/              settings, errors and sign-in
  db/                connection and tables
  llm/               the only code that talks to the model
  planner.py         ranking and bedtime rules, with no I/O
backend/tests/       unit, integration and e2e (browser) tests
backend/requirements/
backend/scripts/     runs the sample notes through the model
frontend/src/
  app/               app shell, navigation and theme switch
  screens/           one folder per screen, with its styles
  components/        shared pieces
  api/               calls to the server, one file per subject
  styles/            colours and shared styles
samples/notes/       invented notes and what the model returned
samples/calendar/    invented calendar file and timetables
docs/                requirements, design and AI log
```

Design documents: [requirements](docs/requirements/BRS.md), [screens](docs/design/UIUX.md), [high-level design](docs/design/HLD.md), [low-level design](docs/design/LLD.md).
