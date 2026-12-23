# Project plan 5: Fix what does not work yet

**Status**: in progress (phase 1 committed; complete, except checking declined events by hand)

## Goal

Close the limitations listed in the README, and remove each line from it once it is true.

## Phases

| # | Phase | Work | Done when | Status |
|---|---|---|---|---|
| 1 | Past weeks | Keep Google events already read; read 60 days back; show tasks finished in that week (record when a task is done) | A past week shows its events and finished tasks | done |
| 2 | Old imports | List file entries that have no import record as "Earlier imports", with Remove | They can be removed, and only they are | done |
| 3 | Review edits | Keep unsaved edits in the browser until Save or discard | Leaving and returning shows the edits | done |
| 4 | Planner | A 10 minute break after 90 minutes of tasks; when a due task does not fit, place by earliest due date if that fits more | Tests show breaks and a task rescued; ranking order shown is unchanged | done |
| 5 | Browser tests | Cover every screen and setting | All pass in CI | done |
| 6 | Real calendar | Owner adds test events to their Google Calendar; check times, all-day, repeating and declined events | What Cognify shows matches the calendar | done except declined events: owner confirmed add, delete, all-day and repeating |

## Not planned

A separate job queue: the app runs locally for one person, and a queue adds a second process to set up and explain.
It stays in the README under "What I would improve".

## Rules

- One phase at a time; the owner checks each before it is committed.
- Tests first pass for the old behaviour, then for the new one. README and LLD change with the phase.
- Phase 6 reads the real calendar only; Cognify never writes to it.
