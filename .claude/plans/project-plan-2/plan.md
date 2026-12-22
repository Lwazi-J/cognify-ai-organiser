# Project plan 2: Build Cognify

**Status**: paused (phase 2 not started)

## Basis

Signed-off BRS, screens, HLD and `docs/LLDs/LLD_cognify-ai-organiser.md`. Stack: Python 3.13 with FastAPI and SQLite; React and TypeScript with Vite on Node 22. No cloud infrastructure.

## Rules

- Each phase ends with passing tests and a check by the owner before the next starts.
- Work is on `main`. One commit per approved phase, pushed to the public GitHub repository, staging named files only.
- Never committed: `.env`, database files, the job spec PDF, screenshots, Google credential files.
- Tests use stand-ins for Google and the model. The app has no sign-in bypass.
- `docs/ai-log.md` records, as they happen, how AI was used and where it was wrong (needed for the README).

## Phases

| # | Phase | Stories | Done when | Status |
|---|---|---|---|---|
| 1 | Skeleton, database, Google sign-in | 1.5 | You sign in and see your name; another user's records cannot be read in tests | complete |
| 2 | Paste, review, task list, typed tasks | 1.1, 1.2, 2.1, 2.5 | A pasted note becomes tasks after your review | waiting |
| 3 | Profile, planner, Today plan, bedtime, night shift | 3.3, 3.1, 3.2 | Planner tests pass; Today shows ranked tasks with reasons | waiting |
| 4 | Calendar file, Google Calendar, timetables | 1.6, 1.3, 1.4 | Your calendar events and a photographed timetable appear in the plan | waiting |
| 5 | Sample notes, README, `.env.example`, run steps | | A fresh copy runs by following the README | waiting |
| 6 | Groups, source note, delete note, week view, questions | 2.2, 2.3, 2.6, 3.4, 2.4 | Tests pass and you have tried each one | waiting |

Phases 1 to 5 are a complete submission. Phase 6 is built only if you want it; anything left out is listed in the README.

## Needed from you

| # | Item | Needed by |
|---|---|---|
| 1 | Google Cloud project: OAuth web client, Calendar API enabled, app in Testing, your account and the assessor's added as test users | Phase 1 check |
| 2 | Gemini API key | Phase 2 check |
| 3 | Both kept in `backend/.env` on your machine, never pasted into chat | Phase 1 check |
| 4 | Demo video, up to three minutes | After phase 5 |
| 5 | Application form: CV, GitHub profile, repository link | By 8 January 2027 |

## Open

- Gemini model name: chosen in phase 2 from the current free tier (LLD TBC1).
