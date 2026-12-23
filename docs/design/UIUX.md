# UI/UX Specification — Cognify

## 1. Purpose & Baseline

Cognify is a web app that turns notes, calendar events and timetables into a ranked plan for people who study, work or both. These screens are designed from [the BRS](../requirements/BRS.md). The design favours one obvious next action on each screen and shows the reason for every ranking.

## 2. Personas

| # | Persona | Role | Goal | Pain point |
|---|---|---|---|---|
| 1 | Thandi | Full-time student | Submit on time and sleep before exams | Does not know where to start |
| 2 | Sipho | Works and studies | Keep what was agreed and balance the evenings | Forgets actions from meetings |
| 3 | Lerato | Full-time employee | Finish within the working day | Finds overload too late |

## 3. Information Architecture

```
Cognify
├── Sign in
├── Setup (first visit)
└── Signed in
    ├── Today          (home)
    ├── Week
    ├── Tasks
    │   └── Source note
    ├── Add note
    │   └── Review items
    ├── Ask
    ├── Calendar
    │   └── Review import
    └── Settings       (profile, hours, sign out)
```

## 4. Screen Flow

```mermaid
flowchart LR
    Start([Open Cognify]) --> In{Signed in?}
    In -->|no| SignIn[Sign in]
    SignIn --> Ok{Google accepts?}
    Ok -->|no| SignIn
    Ok -->|yes| Prof
    In -->|yes| Prof{Profile set?}
    Prof -->|no| Setup[Setup] --> Today
    Prof -->|yes| Today[Today]
    Today --> Add[Add note] --> Read{Note read?}
    Read -->|no, text kept| Add
    Read -->|yes| Review[Review items] --> Tasks[Tasks]
    Tasks --> Source[Source note]
    Today --> Week[Week]
    Today --> Ask[Ask] --> Source
    Today --> Cal[Calendar] --> Import[Review import] --> Cal
    Today --> Settings[Settings] -->|sign out| SignIn
    Expired([Session ended]) --> SignIn
```

## 5. Screens — Wireframes

Every signed-in screen has the same navigation: Today, Week, Tasks, Add note, Ask, Calendar and Settings.

### 5.1 Sign in

Story 1.5.

#### Wireframe

```
┌────────────────────────────────────────────┐
│                  [logo]                    │
│                 Cognify                    │
│   Know what to do first, and when to stop  │
│   ☰ Notes into tasks  ✓ What first  ☾ Sleep│
│                                            │
│        [ Sign in with Google ]             │
│                                            │
│   Cognify reads your calendar. It never    │
│   changes it.                              │
│                                            │
│   ! Sign-in did not finish. Try again.     │  (only after a failure)
└────────────────────────────────────────────┘
```

### 5.2 Setup and Settings

Stories 3.3, 1.5. The same form is used on the first visit and in Settings.

#### Wireframe

```
┌────────────────────────────────────────────┐
│ How do you spend your week?                │
│   ( ) I study   ( ) I work   (•) Both      │
│                                            │
│ Working days  [M][T][W][T][F][ ][ ]        │
│ Working hours [08:00] to [16:30]           │
│ Sleep target  [8] hours                    │
│ Getting ready [1] hour                     │
│ Getting home  [1] hour  (night shifts)     │
│                                            │
│ Calendar: not connected  [ Allow access ]  │
│                                            │
│ [ Save ]                      Sign out     │
└────────────────────────────────────────────┘
```

Working days and hours are hidden for a student. "Sign out" appears only in Settings.

### 5.3 Today

Stories 3.1, 3.2, 2.1.

#### Wireframe

```
┌──────────────────────────────────────────────────────────┐
│ Today, Tue 12 Jan                        [ + Add note ]  │
│ Bed by 23:00 · first thing tomorrow: class 08:00         │
│ Free for tasks tonight: 3 h                              │
├──────────────────────────────────────────────────────────┤
│ 1 [ ] Submit database assignment          STUDY   2 h    │
│       Due today                                          │
│ 2 [ ] Send client summary                 WORK    1 h    │
│       Overdue by 1 day · agreed in "Monday stand-up"     │
│ 3 [ ] Read chapter 4                      STUDY   1 h    │
│       Exam on Friday                                     │
├──────────────────────────────────────────────────────────┤
│ ! Does not fit before bed: Read chapter 4  [ Change ]    │
├──────────────────────────────────────────────────────────┤
│ Commitments   08:00-16:30 Work · 18:00-19:00 Class       │
└──────────────────────────────────────────────────────────┘
```

Under "Do this first" and the bedtime, the rest of the queue is a grid of numbered cards, and "Your time" is a one-day time grid starting at the current hour, with the same details card as the other grids.

States:
- **No tasks:** "Nothing is due. Add a note or import a timetable." Commitments still show.
- **Bedtime passed:** the header gives the hours of sleep still possible.
- **No commitment tomorrow:** the bedtime is labelled as based on a default wake time.
- **Night shift:** the header reads "Sleep 07:00 to 15:00, once you are home"; after waking, the plan runs until the next shift. A commitment inside the sleep time is flagged.

### 5.4 Add note and Review items

Stories 1.1, 1.2.

#### Wireframe

```
┌────────────────────────────────────────────┐
│ Add a note            Written [12 Jan 2027]│
│ ┌────────────────────────────────────────┐ │
│ │ Paste meeting notes or a transcript    │ │
│ └────────────────────────────────────────┘ │
│ Your note is sent to an AI model to read.  │
│                         [ Read my note ]   │
└────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│ Summary: Team agreed the client demo moves to Friday.    │
├──────────────────────────────────────────────────────────┤
│ Keep  Action               Owner       Due        Type   │
│ [x]   Send client summary  [Me     ]   [15 Jan] "Friday" [Work] │
│ [x]   Book demo room       [Lerato ]   [ no date ] [Work]│
│ [x]   Update slides        [ no owner] [ no date ] [Work]│
│ [ + Add item ]                                           │
│                             [ Discard ]  [ Save tasks ]  │
└──────────────────────────────────────────────────────────┘
```

States:
- **Reading:** the box and button are disabled and a message says other screens can be used; coming back, or reloading, shows the progress or the review.
- **Reading failed:** the text stays in the box with "Could not read the note. Try again."
- **No actions found:** the summary shows with "No action items found."
- **Invalid field:** it is outlined and explained, and nothing is saved until it is fixed.

### 5.5 Tasks and Source note

Stories 2.1, 2.2, 2.3, 2.5, 2.6.

#### Wireframe

```
┌──────────────────────────────────────────────────────────┐
│ Tasks   Group by [Due date ▼]  Show done [ ]  [+ Task]   │
├────────────────────────────┬─────────────────────────────┤
│ DO NOW                     │ PLAN IT                     │
│ [ ] Send client summary    │ [ ] Submit assignment 2     │
├────────────────────────────┼─────────────────────────────┤
│ FIT IT IN                  │ CAN WAIT                    │
│ [ ] Read chapter 5         │ [ ] Clear old branches      │
└────────────────────────────┴─────────────────────────────┘

┌────────────────────────────────────────────┐
│ ‹ Back      Monday stand-up, 11 Jan 2027   │
│ Summary: ...                               │
│ Original note: ...                         │
│                            [ Delete note ] │
└────────────────────────────────────────────┘

┌────────────────────────────────────────────┐
│ Add or edit task                           │
│ Title    [                               ] │
│ Due      [        ]   Priority [Medium ▼]  │
│ Group    [        ]   Takes    [1] hours   │
│ Type     (•) Work  ( ) Study               │
│                     [ Cancel ]  [ Save ]   │
└────────────────────────────────────────────┘
```

"Group by" offers due date, and module or project. By due date the tasks sit in four boxes: **due soon** (overdue or within seven days) against **high priority**. Done tasks have their own box; by module or project there is a box for each. On a narrow screen the boxes stack. Source is shown as the note's title, "Timetable", "Calendar" or "Typed in". Selecting a task's title opens the edit form; an estimate that was not given reads "1 h assumed". "Delete note" asks for confirmation, says that its tasks are kept, and a deleted note shows "This note is no longer available."

### 5.6 Week

Story 3.4.

#### Wireframe

```
┌──────────────────────────────────────────────────────────┐
│ Week of 11 Jan                             [ ‹ ]  [ › ]  │
│ ! Does not fit this week: Revise module 3                │
│        Mon     Tue     Wed     Thu     Fri    Sat   Sun  │
│                Done: …                                   │
│ 08:00 ░Summary ░       ░Slides ░       ░                 │
│ 10:00 ░       ░       ░       ░       ░Demo             │
│ 17:00  Assign.  Class   Ch. 4                            │
│        2 h free 0 free  2 h free …                       │
│        bed 23:00                                         │
└──────────────────────────────────────────────────────────┘
 ░ work hours
```

A time grid, the same component as the class timetable. Tasks and bookings sit at their times and overlaps go side by side. Work hours are shaded behind the work tasks placed in them. All-day and finished tasks are listed above each day, free hours and bedtime below. On a narrow screen the grid scrolls inside its box and starts at today.

The arrows move a week at a time, from 52 weeks back to 8 ahead; **This week** returns. A past week shows bookings and finished tasks. Google events are read from 60 days back.

Hovering over an event on the month, class, exam or week grid shows its title, time, type and module. A click or tap keeps the card open; Esc or a click elsewhere closes it.

### 5.7 Ask

Story 2.4.

#### Wireframe

```
┌────────────────────────────────────────────┐
│ Ask about your notes                       │
│ [ What did we decide about the demo? ] [Ask]│
├────────────────────────────────────────────┤
│ The demo moves to Friday.                  │
│ From: Monday stand-up, 11 Jan  ›           │
└────────────────────────────────────────────┘
```

States: "Not found in your notes"; two notes that disagree are both shown with their dates; a failed request keeps the question and offers "Try again".

### 5.8 Calendar and Review import

Stories 1.3, 1.4, 1.6, 1.7.

#### Wireframe

```
┌────────────────────────────────────────────┐
│ Calendar                                   │
│ Google Calendar: last read 07:45 [Refresh] │
│ [ Calendar file ][ Class table ][ Exam ]   │
│ ┌────────────────────────────────────────┐ │
│ │ January 2027           [<][Today][>]   │ │
│ │ Mon Tue Wed Thu Fri Sat Sun            │ │
│ │ month grid, or week grid for classes   │ │
│ └────────────────────────────────────────┘ │
│ Upload                                     │
│ PDF, scan, photo (JPG, PNG), CSV or text   │
│ or paste a timetable ┌──────────────────┐  │
│                      └──────────────────┘  │
└────────────────────────────────────────────┘

┌──────────────────────────────────────────────────┐
│ Found 6 entries                                  │
│ [x] Databases class  Tue 18:00-19:00             │
│ [x] Databases exam   15 Jan 09:00                │
│ [ ] Networks exam    ! no date: fill in or drop  │
│ Classes repeat weekly until [ date ]             │
│ ! Overlaps: Databases class and Team meeting     │
│                       [ Cancel ]  [ Import 2 ]   │
└──────────────────────────────────────────────────┘
```

Views, by tab (read only):
- **Calendar file:** a month grid of everything booked, coloured by kind; a chosen day lists its entries. On a phone, entries are dots.
- **Class timetable:** a week grid, Monday to Friday plus the weekend when it has classes, opening at the next class. Overlapping classes sit side by side.
- **Exam timetable:** a month grid of exams opening at the next one, with their times listed.

States:
- **Permission missing or ended:** "Cognify cannot read your calendar. [ Reconnect ]". Events already read stay.
- **Unreadable file:** the message names the file types accepted.
- **Imported:** each import is listed with its type, number of entries, dates and first titles, with Remove. Removing asks for confirmation and says when study tasks go with it.

## 6. Colour Mask & Style Assets

A dark theme taken from the logo: a "C" of diagonal rounded dashes shading from blue through purple and pink to orange, on black.

| # | Role | Hex | Usage |
|---|---|---|---|
| 1 | Background | `#000000` | Page |
| 2 | Surface | `#0F0F17` | Cards |
| 3 | Border | `#2A2A3D` | Card and navigation edges |
| 4 | Text | `#F4F4F8` | Body text |
| 5 | Muted text | `#A9A9BD` | Reasons and hints |
| 6 | Blue | `#2F7BF6` | Gradient end, focus outline |
| 7 | Purple | `#A558C4` | Gradient, hover edges |
| 8 | Pink | `#FF477D` | Gradient, overdue and errors |
| 9 | Orange | `#FF7C33` | Gradient start |
| 10 | Warning | `#FFB26B` | Work that does not fit, clashes |
| 11 | Link | `#6FA4FF` | Links |

The logo appears large on the sign-in screen and small beside the name in the header and browser tab. The gradient is used for the name, icons and accents, never for body text.

## 7. Design Tokens & Components

- **Type:** Segoe UI or the system sans-serif; 14, 16, 22 and 40 px.
- **Spacing:** multiples of 4 px; cards have 20 px corners, buttons are pill-shaped.
- **Icons:** one outline set with rounded stroke ends, drawn in the logo gradient, always beside a text label.
- **Components:** navigation, task row, category chip, reason line, notice banner, note box, review table, day column, file upload, button, form field.

## 8. Interaction & Motion

- Ticking a task marks it done at once, with "Undo" shown. If saving fails, the tick is reversed and the failure is explained.
- Nothing read from a note or a file is saved until the user confirms it.
- Discarding a review and dropping an item ask for confirmation only when the user has made edits.
- Motion is limited to short fades and respects the reduced-motion setting.

## 9. Accessibility (WCAG 2.1 AA)

- Text colours meet a contrast of at least 4.5:1 on the background.
- Overdue, work, study and warnings are always written as words or symbols, never colour alone.
- Every action works from the keyboard, with a visible focus outline, in reading order.
- Every field has a label; errors are linked to their field and announced.
- Loading and saved messages are announced to screen readers.

## 10. Responsive Behaviour

| # | Width | Behaviour |
|---|---|---|
| 1 | Up to 700 px | One column; navigation at the bottom with Today, Tasks, Add note and Settings |
| 2 | 701 to 1024 px | Navigation at the side; cards stack in one column below 900 px |
| 3 | Over 1024 px | Navigation at the side; content at most 1040 px wide |

On narrow screens the week shows as a list of days, and each review row becomes a card.

---

## Appendix — Document History

| Date | Version | Change (ideally two sentences, at most three) | Commit |
|---|---|---|---|
| 2026-12-22 | 0.1 | First draft from the signed-off BRS. | c673cbf |
| 2026-12-22 | 0.2 | Added the task form and note deletion. | c673cbf |
| 2026-12-22 | 0.3 | Added night-shift sleep and scanned timetables. | c673cbf |
| 2026-12-22 | 0.4 | Adopted the logo, its dark theme and matching icons. | c673cbf |
| 2026-12-22 | 0.5 | Redesigned the layout: side navigation from 701 px, bottom navigation below it, and Today led by a "Do this first" card, a bedtime panel and a timeline. Screens not yet built are left out of the navigation. | 2b5e8f3 |
| 2026-12-22 | 0.6 | Week shows today to Sunday without previous or next arrows. The list of saved notes is on the Ask screen. | 40ca82d |
| 2026-12-22 | 0.7 | Added a light theme with a switch (dark stays the default) and a faint logo watermark. Light text colours are darkened to keep contrast. | 40ca82d |
| 2026-12-22 | 0.8 | The side navigation can be resized from 200 to 420 px by dragging or with the arrow keys, and the width is remembered. | 9fcdec5 |
| 2026-12-23 | 0.9 | Calendar lists imports and can remove one. | Remove-import commit |
| 2026-12-23 | 1.0 | Review items show the line of the note they came from. | Phase 3 commit |
| 2026-12-23 | 1.1 | Week has previous and next arrows and a This week button. | Phase 2 commit |
| 2026-12-23 | 1.2 | Add note no longer waits on the screen for the model. | Phase 4 commit |
