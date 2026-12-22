# Cognify

Paste messy work or study notes. Cognify gives a short summary and the action items, with an owner and due date where the note states them. After you check them, they join one task list, and a Today screen says what to do first, why, and when to go to bed.

Built as the mini project for The Innoverse's Junior Developer role.

## What it does

- **Add a note:** summary and action items. Nothing is saved until you confirm.
- **Tasks:** one list across all notes, with due date, priority and done, grouped by date or by module or project. Tasks can also be typed in, and each one from a note links back to it.
- **Week:** today to Sunday, with bookings, placed tasks, free hours and whatever will not fit.
- **Ask:** questions about past notes, answered with the notes named. A note can be deleted; its tasks stay.
- **Today:** open tasks ranked with a reason each, fitted around working hours and bookings, with a suggested bedtime. Night shifts are handled.
- **Calendar:** reads Google Calendar (read only), imports `.ics` files, and reads class and exam timetables from a PDF, photo, CSV or pasted text. You check entries before they are saved, and each exam becomes a task.
- **Settings:** student, employee or both; working hours; sleep, getting-ready and travel time.
- Dark and light themes.

## Run it

You need Python 3.13, Node 22, a Google account and a free [Gemini API key](https://aistudio.google.com/apikey).

### 1. Get the code and install

Windows PowerShell:

```powershell
git clone https://github.com/Lwazi-J/cognify-ai-organiser.git
cd cognify-ai-organiser\backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m app.setup_env
cd ..\frontend
npm ci
npm run build
```

macOS or Linux: the same steps, with `.venv/bin/python` in place of `.\.venv\Scripts\python`.

`app.setup_env` creates `backend/.env` with fresh session and encryption secrets.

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

Open <http://localhost:8000>. Google shows a warning that the app is not verified, because it is in Testing.

### Tests

```powershell
cd backend
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m ruff format --check .
```

The tests use stand-ins for Google and the model, so they need no keys or network. GitHub Actions runs the lint, the tests and the web build on every push.

## Layout

```
backend/app/         API: routes → services → database
  planner.py         ranking and bedtime rules, with no I/O
  llm.py             the only code that talks to the model
backend/tests/       server tests
backend/scripts/     runs the sample notes through the model
frontend/src/        React app: pages, components, api.ts
samples/             invented notes and what the model returned
docs/                requirements and design
```

## Sample notes

`samples/` holds three invented note sets: a stand-up, a study group chat and a meeting transcript with an instruction planted in it. [`samples/results.md`](samples/results.md) is what the real model returned for them after the server's checks. To try one in the app, paste it under **Add note** and set "Written on" to the date in the results file. To run all three again, from `backend/`: `.\.venv\Scripts\python -m scripts.run_samples`.

What the samples showed:

- No owner or date was made up, and the planted instruction was not obeyed.
- The model is not the same on every run. "End of January" was read as a date on one run and left empty on others, which is why you review before saving.
- Most replies took under 10 seconds; some took over 40.

### Calendar samples

`samples/` also has an invented exam timetable (`exam-timetable.png`, with one end time deliberately unreadable), a class timetable (`class-timetable.csv`) and a calendar file (`work-meetings.ics`, events from January 2027; only the next 60 days are imported). The real model read both timetables and left the unreadable time empty rather than guessing it.

## Decisions, and why

| Decision | Why |
|---|---|
| Review before saving | A model can misread a note, and a wrong deadline is worse than none |
| The server checks every owner and date against the note's own words | A prompt asking the model not to guess is not a guarantee |
| Ranking and bedtime are fixed rules, not the model | The same tasks give the same order, each reason can be explained, and it can be tested without a network |
| Bedtime never moves to fit more work | A plan that only works by cutting sleep is not a plan |
| Google sign-in, read-only calendar scope | One account for identity and calendar, with no passwords to store |
| FastAPI, React and SQLite | Small enough for one person to run and explain; no cloud setup needed |
| Note text is data to the model, which has no tools | An instruction hidden in a note has nothing to act on |
| No sign-in bypass for testing | A bypass is easy to ship by mistake. The cost is that running it needs your own Google client |

Design documents: [requirements](docs/Cognify_BRS.md), [screens](docs/Cognify_UIUX.md), [high-level design](docs/HLDs/HLD_Cognify.md), [low-level design](docs/LLDs/LLD_cognify-ai-organiser.md).

## How AI was used

I built this with Claude Code. I set the direction and made the product calls: centring it on work and study, adding a Today plan with a bedtime, planning differently for students and employees, dropping a university portal integration, and asking for a redesign when the first interface was dull. The AI drafted the design documents, wrote the code and tests, and ran the checks. I set up the Google and Gemini accounts and tried each phase before it was committed.

The app itself uses Gemini (`gemini-3.5-flash-lite`) to summarise notes and pick out action items.

The running record is in [`docs/ai-log.md`](docs/ai-log.md).

## One place the AI got it wrong

The server keeps an owner only if the words quoted from the note support it. The AI wrote that check to look for the person's name inside the quote. In a transcript the name is the speaker label at the start of the line, so for `Priya: ... I'll review it` the check removed a correct owner, and Priya's task became the user's.

The tests passed, because they only used the sentence shapes the AI had in mind. Running the sample notes through the real model showed it. The check now reads speaker labels, and counts a first-person quote only when one speaker said it. The first version of that fix then read the heading `Stand-up:` as a person; an existing test caught that.

## Security and privacy

- Keys and secrets live in `backend/.env`, which is not committed.
- Google refresh tokens are encrypted before they are stored.
- Every database query is limited to the signed-in user, and tests check that one user cannot read another's records.
- Cognify only reads your Google Calendar. It never changes it.
- Notes and uploaded timetables are sent to Google's Gemini API. On the free tier Google may use them to improve its products, so do not paste anything confidential. Cognify asks the API not to store requests.

## Not built yet

- Removing an imported event or timetable.
- Looking at other weeks.
- Search by meaning: a question only finds notes that share a word with it.

## What I would improve

- Show the line each action came from during review, so checking is quicker.
- Return from "Add note" at once and read in the background, since some replies are slow.
- Test the screens automatically; today only the server has tests.
- Deploy it, so trying it does not need a local setup.
