# Project plan 6: Calendar and timetable views

**Status**: complete

## Goal

Replace the "Coming up" list on the Calendar screen with graphical views, one per tab.

| Tab | View | Shows |
|---|---|---|
| Calendar | Month grid, arrows and "Today", tap a day for its details | Everything: Google events, file events, classes, exams, coloured by kind |
| Class timetable | Week grid, days across and hours down (weekend only when used) | Classes |
| Exam timetable | Month grid that opens at the next exam, with the exam times listed under it | Exams |

The upload form stays on each tab, under its view. The "Imported" list with Remove stays.

## How

- One server read, `GET /v1/calendar/entries?from=&to=`, returns entries with their kind, past ones included.
- Own CSS grid components in `screens/calendar/`; no calendar library.
- Read only: nothing can be dragged or edited, and Google Calendar is never written to.
- On a phone: the month shows dots, and the week grid scrolls inside its own box.
- Light and dark themes.

## Phases

| # | Phase | Done when | Status |
|---|---|---|---|
| 1 | Entries read and month view | Past and future months show every entry; tests pass | done |
| 2 | Class week grid | Classes sit at their times; overlaps are side by side | done |
| 3 | Exam view | Opens at the next exam | done |
| 4 | Finish | Browser tests, no sideways scroll on a phone, README, LLD, demo guide and video script updated | done |

One commit after the owner has checked the result.
