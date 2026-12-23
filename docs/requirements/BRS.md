# Business Requirements Specification — Cognify

**Status:** Signed off

---

## 1. Introduction

### 1.1 Purpose

Students, employees, and people who are both, keep their commitments in several places: a calendar, a class timetable, an exam timetable, meeting notes and their own memory. Deadlines are missed, it is unclear what to do first, and what was agreed in a conversation is forgotten.

Cognify brings these into one place. It turns messy notes into action items, ranks work and study tasks together, arranges them into the free hours of the day and week, says why each task is there, and suggests when to sleep.

### 1.2 Scope

**In scope**

- Turning pasted notes or transcripts into a short summary and action items, with an owner and a due date where the text gives them.
- Reviewing and correcting extracted items before they are saved.
- Signing in with a Google account.
- Reading events from the user's Google Calendar, and importing calendar files, class timetables and exam timetables.
- One task list across all sources, showing what is due, overdue and done, and what matters most.
- Grouping tasks by module or project, and tracing a task back to its note.
- A profile saying whether the user is a student, an employee or both, with their usual hours.
- A daily plan with a reason for each task, a week view, and a suggested bedtime.
- Answering questions about past notes, naming the note each answer came from.

**Out of scope this version**

- Recording or transcribing audio: a voice note is pasted as a transcript.
- Writing changes back to a calendar: Cognify only reads from them.
- Sharing tasks between users: each user sees only their own.
- Reminders by email, SMS or push notification: the plan is read in the app.
- Native mobile apps.

### 1.3 System Overview

The user signs in with their Google account, allows Cognify to read their calendar, and says whether they are a student, an employee or both. Calendar events are read from Google or imported from an uploaded calendar file. The user pastes notes and imports timetables. For a note, an AI model produces a summary and candidate action items. The user reviews them, fills or leaves the gaps, and confirms. Calendar and timetable entries become commitments, and exams also count as deadlines.

Every confirmed action item is a task. A task is **open** or **done**; an open task past its due date is **overdue**. The Today plan ranks open tasks from work and study together, gives a reason for each, fits them into the hours left around work, classes and other commitments, and suggests a bedtime based on when tomorrow starts. Marking a task done removes it from the plan.

### 1.4 Philosophy

1. **Never invent an owner or a date.** A guessed deadline is worse than a visibly missing one. This rules out filling gaps with defaults.
2. **The user confirms before anything is saved.** AI extraction can be wrong. This rules out adding tasks silently.
3. **Every ranking states its reason.** A plan the user cannot check will not be trusted. This rules out an unexplained score.
4. **Sleep is protected.** A plan that only works by cutting sleep is not a plan. This rules out scheduling work past the suggested bedtime without saying so.

---

## 1A. Personas & User Journeys

### 1A.1 Personas

**Product: Cognify**

#### Persona: Thandi

- **Name:** Thandi
- **Role:** Full-time university student using Cognify for coursework.
- **Responsibilities:** "Attend classes, hand in assignments on time and pass my exams."
- **I care about:** Not missing a submission, knowing where to start, having time to sleep before a test.
- **I do not care about:** Setting up categories, tags or settings before I can use it.
- **Wish list:**
  - It would be great if I could load my class and exam timetables once, because then I would see deadlines and classes together.
  - It would be great if the system could tell me what to do first and why, because then I would stop guessing.
  - It would be great if we had a suggested bedtime, because then I would not work through the night before an exam.

#### Persona: Sipho

- **Name:** Sipho
- **Role:** Part-time student with a day job, using Cognify for both.
- **Responsibilities:** "Deliver what I promise at work and keep up with my modules in the evenings."
- **I care about:** Remembering what I agreed to in meetings, and balancing work against study.
- **I do not care about:** Maintaining the same task in two tools.
- **Wish list:**
  - It would be great if I could paste my meeting notes, because then my actions would be captured before I forget them.
  - It would be great if the system could show where a task came from, because then I could check what was agreed.
  - It would be great if we had work and study in one list, because then I would see clashes early.

#### Persona: Lerato

- **Name:** Lerato
- **Role:** Full-time employee using Cognify for work.
- **Responsibilities:** "Deliver my work on time and follow up on what was decided in meetings."
- **I care about:** Keeping promises made in meetings and finishing within my working day.
- **I do not care about:** Anything to do with classes or exams.
- **Wish list:**
  - It would be great if I could see my week's tasks against my working hours, because then I would know early when I am overloaded.
  - It would be great if the system could answer what we decided last week, because then I would not reread every note.
  - It would be great if we had my meetings and actions together, because then I could plan around them.

### 1A.2 User Journeys

**Journey 1 — Thandi: from timetable to a planned day**

```
┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
│ Load       │──▶│ Add course │──▶│ See what   │──▶│ Work from  │──▶│ Go to      │
│ timetables │   │ notes      │   │ is due     │   │ today plan │   │ sleep      │
└────────────┘   └────────────┘   └────────────┘   └────────────┘   └────────────┘
 Story 1.5        Story 1.1         Story 2.1        Story 3.1        Story 3.2
 Story 1.4        Story 1.2         Story 2.2
                                    Story 2.5
```

**Journey 2 — Sipho: from meeting to delivery**

```
┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
│ Sign in,   │──▶│ Paste      │──▶│ Check what │──▶│ Plan the   │──▶│ Close off  │
│ calendar   │   │ notes      │   │ was agreed │   │ day        │   │ tasks      │
└────────────┘   └────────────┘   └────────────┘   └────────────┘   └────────────┘
 Story 1.3        Story 1.1         Story 2.3        Story 3.1        Story 2.1
 Story 3.3        Story 1.2         Story 2.4        Story 3.2
 Story 1.5                                                             Story 2.6
 Story 1.6
```

**Journey 3 — Lerato: from working hours to a planned week**

```
┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
│ Set my     │──▶│ Bring in   │──▶│ Look at    │──▶│ Work the   │──▶│ Check what │
│ hours      │   │ meetings   │   │ the week   │   │ day plan   │   │ was decided│
└────────────┘   └────────────┘   └────────────┘   └────────────┘   └────────────┘
 Story 1.5        Story 1.3         Story 3.4        Story 3.1        Story 2.4
 Story 3.3        Story 1.1                          Story 2.1
                  Story 1.6
```

---

## 1B. Actors

### 1B.1 Actor Tree

```
Cognify
├── Human actors
│   └── Users
│       ├── Student
│       ├── Employee
│       └── Working student
├── System actors
│   └── Cognify service
│       ├── Note extraction
│       ├── Task keeping
│       ├── Daily and weekly planning
│       ├── Question answering
│       └── integrations
│           ├── ⇢ AI model
│           ├── ⇢ Google sign-in
│           └── ⇢ Google Calendar
└── Processes
    ├── Capture                [Cognify service]
    └── Daily plan             [Cognify service]
```

### 1B.2 Human Actors

| Actor | Belongs to | Description | How they get access | Main actions |
|---|---|---|---|---|
| Student | Users | Studies full time and manages coursework | Signs in with a Google account | Story 1.5, 1.6, 1.1, 1.2, 1.4, 2.1, 2.2, 2.4, 2.5, 2.6, 3.1 to 3.4 |
| Employee | Users | Holds a job and does not study | Signs in with a Google account | Story 1.5, 1.6, 1.1, 1.2, 1.3, 2.1, 2.4, 2.5, 2.6, 3.1, 3.3, 3.4 |
| Working student | Users | Holds a job and studies | Signs in with a Google account | Story 1.5, 1.6, 1.1, 1.2, 1.3, 2.1, 2.3, 2.4, 2.5, 2.6, 3.1 to 3.4 |

### 1B.3 System Actors

| Service | Capabilities | Used by | Integrations | Epics |
|---|---|---|---|---|
| Cognify service | Note extraction, task keeping, daily and weekly planning, question answering | Student, Employee, Working student | AI model, Google sign-in, Google Calendar | Epic 1, 2, 3 |

### 1B.4 External System Actors

| System | Called by | Purpose | Wave |
|---|---|---|---|
| AI model | Cognify service | Summarise notes, propose action items and answer questions about notes | 1 |
| Google sign-in | Cognify service | Confirm who the user is | 1 |
| Google Calendar | Cognify service | Source of events, read only | 2 |

---

## 2. Epics

### 2.1 Epic List

| # | Epic | Product | What it delivers | Use cases | Stories | Wave |
|---|------|---------|------------------|-----------|---------|------|
| **1** | Capture | Cognify | Notes, events and timetables are in Cognify without retyping | Use case 1.1 notes · Use case 1.2 imports · Use case 1.3 sign-in | Story 1.1 to 1.6 | 1 to 2 |
| **2** | Organise | Cognify | The user can see everything owed, from any source, and ask what was agreed | Use case 2.1 task list · Use case 2.2 ask notes | Story 2.1 to 2.6 | 1 to 3 |
| **3** | Plan my time | Cognify | The user knows what to do first, when, why, and when to stop | Use case 3.1 today plan · Use case 3.2 week view | Story 3.1 to 3.4 | 2 to 3 |

### 2.2 Delivery Waves

| Wave | Stories | Rationale |
|------|---------|-----------|
| 1 | 1.5, 1.1, 1.2, 2.1, 2.5 | Sign-in comes first; tasks must exist and be listed before anything can rank them. |
| 2 | 3.3, 3.1, 3.2, 1.3, 1.6, 1.4, 2.2, 2.3 | The plan needs the user's hours and stored tasks; calendar and timetables add the commitments it plans around. |
| 3 | 3.4, 2.4, 2.6 | The week view builds on the day plan; questions need a store of past notes. |

---

## 2A. Playbacks / Demos

```mermaid
flowchart LR
    PB1["1. Notes to task list"] --> PB2["2. Today plan and sleep"] --> PB3["3. Calendar and timetables"] --> PB4["4. Week view and questions"]
```

- **1. Notes to task list** — Purpose: prove messy notes become correct tasks. Expected outcome: a signed-in user's three different sample notes give summaries and action items in one list. Notes: no imports or daily plan.
- **2. Today plan and sleep** — Purpose: prove the app says what to do first. Expected outcome: a ranked plan with reasons and a bedtime. Notes: uses tasks from notes and the user's working hours.
- **3. Calendar and timetables** — Purpose: prove the plan reflects real commitments. Expected outcome: imported events, classes and exams appear in the plan. Notes: needs the calendar permission.
- **4. Week view and questions** — Purpose: prove the user can look ahead and look back. Expected outcome: the week shows where work does not fit, and a question is answered with its source note. Notes: needs saved notes.

## 3. Use Case Diagrams

### Epic 1 — Capture

```mermaid
flowchart LR
    U((User)) --> N([Paste notes])
    N --> R([Review items])
    R --> S([Saved tasks])
    U --> G([Sign in with Google])
    G --> E([Read calendar events])
    E --> C
    U --> I([Import calendar file or timetable])
    I --> C([Commitments and exam deadlines])
```

### Epic 2 — Organise

```mermaid
flowchart LR
    U((User)) --> L([View one task list])
    L --> D([Mark done])
    U --> AD([Add or edit a task])
    U --> DN([Delete a note])
    L --> G([Group by module or project])
    L --> T([Trace to source note])
    U --> Q([Ask about past notes])
    Q --> AN([Answer with source])
```

### Epic 3 — Plan my time

```mermaid
flowchart LR
    U --> H([Set profile and hours])
    U --> WK([View the week])
    U((User)) --> P([Open Today plan])
    P --> W([Read why each task is there])
    P --> B([See suggested bedtime])
    B --> F{Does the work fit?}
    F -->|no| M([See what to move])
```

---

## 3A. Workflow Definition

```mermaid
flowchart LR
    S([Start]) --> G[Sign in with Google] --> H[Set profile and hours] --> A{Source}
    A -->|notes| X[Extract summary and actions] --> R[User reviews] --> K[Store tasks]
    A -->|calendar or timetable| I[Read or import entries] --> K
    K --> O[Rank open tasks] --> P[Build Today plan and bedtime] --> E([User works and marks done])
    E --> O
```

**Sub-workflows:** none.

## 4. Traceability Matrix

| Business Requirement (source) | User Story Reference | Priority |
|---|---|---|
| Summary and action items from messy text, with owner and due date where given (job spec, section 6) | Story 1.1, Story 1.2 | Critical |
| Action items kept in one place, showing due, done and what matters most (job spec, section 6) | Story 2.1, Story 3.1 | Critical |
| Stop missing deadlines (owner) | Story 2.1, Story 1.4, Story 3.1 | Critical |
| Know what to do first (owner) | Story 3.1 | Critical |
| Do not forget what was agreed (owner) | Story 1.1, Story 2.3 | High |
| Suggested time to sleep (owner) | Story 3.2 | High |
| Arrange hours by whether the user studies, works or both (owner) | Story 3.3, Story 3.1, Story 3.4 | High |
| See the tasks for the week or the day (owner) | Story 3.4, Story 3.1 | High |
| Add a task by hand and set its time estimate (owner) | Story 2.5 | High |
| Delete a note (owner) | Story 2.6 | Medium |
| Answer questions about past notes (owner) | Story 2.4 | Medium |
| Sign in with a Google account (owner) | Story 1.5 | Critical |
| Bring in Google Calendar (owner) | Story 1.3 | High |
| Bring in calendar events from an uploaded file (owner) | Story 1.6 | High |
| Bring in class and exam timetables (owner) | Story 1.4 | High |
| Remove an imported file or timetable (owner) | Story 1.7 | Medium |
| Group work by module or project (owner) | Story 2.2 | Medium |

---

## 5. API Definitions

| API | Purpose | Consumer |
|---|---|---|
| Cognify API | Set the profile, capture notes, manage tasks, import files, answer questions, return the day and week plans | Cognify web app |
| AI model API | Summarise a note, propose action items and answer questions about notes | Cognify service |
| Google sign-in | Confirm the user's identity and record the calendar permission | Cognify service |
| Google Calendar API | Read the user's events | Cognify service |

Every write is validated, and nothing extracted by the AI model is stored as a task before the user confirms it.

---

## 6. Epics and User Stories

### Epic 1 — Capture

**Description:** Getting tasks and commitments into Cognify.
**Business Value:** Anything not captured is missed.

#### Story 1.1: Paste notes

**Feature:** Note capture

**As a** working student,
**I want** to paste messy notes and get a summary and action items,
**So that** what was agreed is not lost.

**Pre-conditions**: The user is signed in and the AI model is reachable.

**Positive Scenario**:
1. The user pastes a note and submits it, with the date the note was written (today unless changed).
2. Cognify returns a short summary and a list of action items.
3. Each item shows its owner and due date where the text gives them, and shows them as missing where it does not.

**Negative Scenario**:
1. The AI model is unavailable or returns an unusable answer.
2. Cognify keeps the pasted text and saves no tasks.
3. The user sees what failed and can try again.

**Edge Case**:
1. The note says "by Friday": the date is worked out from the note's date and shown beside the original words.
2. The note has no action items: Cognify returns the summary and says none were found.

**Acceptance Criteria**:
- [ ] Adding a note returns at once; the user can leave the screen while it is read and finds the review on return.
- [ ] A note with no owner or date for an action yields empty owner and date fields.
- [ ] A relative date is resolved against the note date and the original words are shown.
- [ ] A failed request loses none of the pasted text.
- [ ] Error messages MUST be clear and actionable.

---

#### Story 1.2: Review extraction

**Feature:** Note capture

**As a** student,
**I want** to correct the extracted items before they are saved,
**So that** my list holds only what is true.

**Pre-conditions**: A note has been processed (Story 1.1).

**Positive Scenario**:
1. The user sees the proposed items.
2. They edit, remove or add items, and mark which are theirs.
3. They confirm, and Cognify saves the items as tasks linked to the note.

**Negative Scenario**:
1. An item has an empty title or an invalid date.
2. Cognify does not save it and marks the field.
3. The user corrects it and confirms again.

**Edge Case**:
1. An item is owned by someone else: it is saved as that person's and stays out of the user's Today plan.

**Acceptance Criteria**:
- [ ] Each item read from a note shows the line it came from; a quote that is not in the note is not shown, and the item says so.
- [ ] No extracted item becomes a task without confirmation.
- [ ] Removed items do not appear in the task list.
- [ ] A task owned by another person never appears in the Today plan.
- [ ] Error messages MUST be clear and actionable.

---

#### Story 1.3: Read Google Calendar

**Feature:** Calendar

**As a** working student,
**I want** my Google Calendar events to appear in Cognify,
**So that** my plan fits around my meetings.

**Pre-conditions**: The user is signed in and has allowed Cognify to read their calendar (Story 1.5).

**Positive Scenario**:
1. The user opens Cognify or asks for a refresh.
2. Cognify reads their events from Google Calendar.
3. The events appear as commitments, with changes and cancellations applied.

**Negative Scenario**:
1. Google cannot be reached or the permission has ended.
2. Cognify keeps the events it last read.
3. The user sees when they were last read and can reconnect.

**Edge Case**:
1. A repeating event appears on each date it occurs.
2. An all-day event is shown for the day without blocking every hour.

**Acceptance Criteria**:
- [ ] Refreshing twice creates no duplicate events.
- [ ] An event deleted in Google is gone after a refresh.
- [ ] Cognify never changes the Google Calendar.
- [ ] Event times are shown in the user's time zone.
- [ ] Error messages MUST be clear and actionable.

---

#### Story 1.4: Add timetables

**Feature:** Imports

**As a** student,
**I want** to add my class and exam timetables,
**So that** classes and exams are planned around.

**Pre-conditions**: The user has the timetable as text, a file, a scan or a photograph.

**Positive Scenario**:
1. The user provides a timetable and says whether it is classes or exams.
2. Cognify shows the entries it read.
3. The user corrects them and confirms; each exam also becomes a deadline.

**Negative Scenario**:
1. An entry has no date or time that can be read.
2. Cognify flags it and does not guess.
3. The user fills it in or drops it.

**Edge Case**:
1. Two entries overlap: both are saved and the clash is shown.
2. A scan or photograph is partly unreadable: the unreadable entries are flagged, not guessed.

**Acceptance Criteria**:
- [ ] A confirmed exam appears as a deadline in the task list.
- [ ] An entry without a readable date is never saved with an assumed one.
- [ ] Overlapping entries are reported.
- [ ] Scanned PDF, JPG and PNG timetables are accepted as well as text ones.

---

#### Story 1.5: Sign in with Google

**Feature:** Access

**As a** student,
**I want** to sign in with my Google account,
**So that** Cognify can read my calendar and show only my own data.

**Pre-conditions**: The user has a Google account that Google allows to use Cognify.

**Positive Scenario**:
1. The user chooses to sign in with Google.
2. Google asks them to allow Cognify to read their calendar.
3. They accept and arrive in Cognify, which shows their own data.

**Negative Scenario**:
1. The user cancels, or Google refuses the sign-in.
2. Cognify shows no data.
3. The user is told why and can try again.

**Edge Case**:
1. The user signs in but declines the calendar permission: Cognify works without events and offers to connect later.
2. The permission expires or is withdrawn: the user is asked to sign in again and loses no tasks.

**Acceptance Criteria**:
- [ ] No page showing user data opens without signing in.
- [ ] One user never sees another user's notes, tasks or events.
- [ ] Cognify asks only to read the calendar, never to change it.
- [ ] Cognify never sees or stores the Google password.
- [ ] Signing out ends access until the next sign-in.
- [ ] Error messages MUST be clear and actionable.

---

#### Story 1.6: Import a calendar file

**Feature:** Calendar

**As an** employee,
**I want** to upload a calendar file,
**So that** events from a calendar Cognify is not connected to are planned around.

**Pre-conditions**: The user is signed in and has a calendar export file.

**Positive Scenario**:
1. The user uploads the file.
2. Cognify shows the events found.
3. The user confirms and they are saved as commitments.

**Negative Scenario**:
1. The file is not a readable calendar.
2. Cognify imports nothing.
3. The user is told which file type is expected.

**Edge Case**:
1. The same file is imported twice: no event is duplicated.
2. An event is in both the file and Google Calendar: it appears once.

**Acceptance Criteria**:
- [ ] Importing a file twice leaves the number of commitments unchanged.
- [ ] An event with the same title, start and end from both sources appears once.
- [ ] A Google refresh does not remove events imported from a file.
- [ ] Error messages MUST be clear and actionable.

---

#### Story 1.7: Remove an import

**Feature:** Calendar

**As a** user,
**I want** to remove a file or timetable I imported,
**So that** a wrong or outdated import does not shape my plan.

**Pre-conditions**: The user is signed in and has imported entries.

**Positive Scenario**:
1. The user chooses to remove an import.
2. Cognify asks the user to confirm.
3. The entries it added, and any exam tasks made from them, are removed.

**Negative Scenario**:
1. The user cancels.
2. Nothing is removed.

**Edge Case**:
1. Entries imported before this feature cannot be traced to an import and are not listed.
2. An entry that was also in a later file belongs to the first import; importing the later file again restores it.

**Acceptance Criteria**:
- [ ] Removing an import leaves other imports, Google events and typed tasks unchanged.
- [ ] A user cannot remove another user's import.

---

### Epic 2 — Organise

**Description:** One view of everything the user owes.
**Business Value:** Scattered lists are how deadlines are missed.

#### Story 2.1: One task list

**Feature:** Task list

**As a** student,
**I want** all my tasks in one list,
**So that** I can see what is due, done and overdue.

**Pre-conditions**: At least one task exists.

**Positive Scenario**:
1. The user opens the list.
2. Tasks from every source are shown with due date, priority and status.
3. The user marks a task done or reopens it.

**Negative Scenario**:
1. A change cannot be saved.
2. The task keeps its earlier state.
3. The user is told and can retry.

**Edge Case**:
1. A task has no due date: it is listed under "No date", not hidden.

**Acceptance Criteria**:
- [ ] An open task past its due date is marked overdue.
- [ ] Tasks and their status are still there after the app is restarted.
- [ ] The user can change a task's priority and due date.

---

#### Story 2.2: Group work

**Feature:** Task list

**As a** student,
**I want** tasks grouped by module or project,
**So that** I can see the load on each.

**Pre-conditions**: Tasks exist.

**Positive Scenario**:
1. Cognify proposes a group for each task where the source names one.
2. The user accepts or changes it.
3. The list can be viewed by group.

**Negative Scenario**:
1. The source names no module or project.
2. The task is left ungrouped.
3. The user can assign a group.

**Edge Case**:
1. The user renames a group: its tasks move with it.

**Acceptance Criteria**:
- [ ] Every task appears in exactly one group or in "Ungrouped".
- [ ] Renaming a group loses no task.

---

#### Story 2.3: Recall what was agreed

**Feature:** Source trace

**As a** working student,
**I want** to open the note a task came from,
**So that** I can check what was agreed.

**Pre-conditions**: The task was saved from a note.

**Positive Scenario**:
1. The user selects the task's source.
2. Cognify shows the original note and its summary.

**Negative Scenario**:
1. The note has been deleted.
2. The task remains.
3. Cognify says the source is no longer available.

**Edge Case**:
1. The task was typed by hand or imported: its source is named as such.

**Acceptance Criteria**:
- [ ] The original note text is shown unchanged.
- [ ] Deleting a note does not delete its tasks.

---

#### Story 2.4: Ask about past notes

**Feature:** Source trace

**As an** employee,
**I want** to ask a question about my past notes,
**So that** I can find what was agreed without rereading them.

**Pre-conditions**: At least one note is saved and the AI model is reachable.

**Positive Scenario**:
1. The user asks a question in their own words.
2. Cognify answers from the saved notes.
3. The answer names the notes it came from, and the user can open them.

**Negative Scenario**:
1. The AI model is unavailable.
2. Cognify gives no answer and keeps the question.
3. The user is told and can retry.

**Edge Case**:
1. The notes do not contain the answer: Cognify says so.
2. Two notes disagree: both are shown with their dates.

**Acceptance Criteria**:
- [ ] A question worded differently from the note still finds it.
- [ ] Every answer names at least one saved note that supports it.
- [ ] A question the notes do not cover is answered "not found in your notes".
- [ ] Deleted notes are never used.
- [ ] Error messages MUST be clear and actionable.

---

#### Story 2.5: Add or edit a task by hand

**Feature:** Task list

**As a** student,
**I want** to add a task myself and set how long it will take,
**So that** work that is in no note or calendar is planned too.

**Pre-conditions**: The user is signed in.

**Positive Scenario**:
1. The user enters a title, and optionally a due date, group, priority and time estimate.
2. Cognify saves the task.
3. It appears in the list and the plans.

**Negative Scenario**:
1. The title is empty or the estimate is not a positive number.
2. Cognify does not save and marks the field.
3. The user corrects it.

**Edge Case**:
1. No estimate is given: 1 hour is used and labelled as assumed.

**Acceptance Criteria**:
- [ ] A task added by hand is listed with its source as typed in.
- [ ] Changing an estimate changes the next day and week plan.
- [ ] Error messages MUST be clear and actionable.

---

#### Story 2.6: Delete a note

**Feature:** Source trace

**As a** working student,
**I want** to delete a note,
**So that** private text I no longer need is gone.

**Pre-conditions**: At least one note is saved.

**Positive Scenario**:
1. The user chooses to delete a note.
2. Cognify asks for confirmation.
3. The note and its summary are removed; its tasks remain.

**Negative Scenario**:
1. The deletion cannot be saved.
2. The note is kept.
3. The user is told and can retry.

**Edge Case**:
1. A task from the deleted note shows that its source is no longer available.

**Acceptance Criteria**:
- [ ] A deleted note is never used to answer a question.
- [ ] Deleting a note deletes no task.
- [ ] Error messages MUST be clear and actionable.

---

### Epic 3 — Plan my time

**Description:** Deciding what to do first and when to stop.
**Business Value:** A list alone does not tell the user where to start.

#### Story 3.1: Today plan

**Feature:** Daily plan

**As a** working student,
**I want** work and study tasks ranked together with reasons,
**So that** I know what to do first.

**Pre-conditions**: At least one open task of the user's own exists.

**Positive Scenario**:
1. The user opens the Today plan.
2. Cognify ranks open tasks by overdue status, due date, nearness of a related exam and the priority the user set.
3. Each task shows the reason for its place, and the day's commitments are shown with it.

**Negative Scenario**:
1. The AI model is unavailable.
2. Cognify still shows the ranked plan and reasons.
3. Nothing in the plan is lost or reordered at random.

**Edge Case**:
1. More work is due than the day can hold: Cognify says so and names what does not fit.
2. No open tasks: the plan says so and shows the commitments.

**Acceptance Criteria**:
- [ ] Every task in the plan shows a reason that matches its data.
- [ ] The same tasks on the same day give the same order.
- [ ] An overdue task is never ranked below a task of equal priority that is not yet due.
- [ ] Work and study tasks appear in one ranking.

---

#### Story 3.2: Suggested sleep time

**Feature:** Daily plan

**As a** student,
**I want** a suggested bedtime,
**So that** I rest enough for tomorrow.

**Pre-conditions**: The user has a sleep target and a getting-ready time (defaults: 8 hours and 1 hour).

**Positive Scenario**:
1. Cognify finds tomorrow's first commitment.
2. It subtracts the getting-ready time and the sleep target.
3. The Today plan shows the bedtime and the time left for tasks.

**Negative Scenario**:
1. Tonight's tasks do not fit before the bedtime.
2. Cognify keeps the bedtime and names the tasks to move.
3. The user decides whether to move them or stay up.

**Edge Case**:
1. Nothing is scheduled tomorrow: a default wake time of 07:00 is used and labelled as a default.
2. The bedtime has already passed: Cognify says so and shows the sleep still possible.
3. Tomorrow's first commitment is late in the day: the wake time is still no later than 07:00.
4. The user works a night shift: sleep starts when they get home, and the plan starts when they wake.

**Acceptance Criteria**:
- [ ] With a first commitment at 08:00 and the default settings, the suggested bedtime is 23:00.
- [ ] Changing the sleep target changes the bedtime by the same amount.
- [ ] No task is scheduled after the bedtime without a warning.
- [ ] With a shift ending at 06:00, 1 hour to get home and 8 hours of sleep, sleep is 07:00 to 15:00.
- [ ] A commitment that falls inside the sleep time is shown as a clash.

---

#### Story 3.3: Set my profile and hours

**Feature:** Profile

**As a** working student,
**I want** to say whether I study, work or both, and give my usual hours,
**So that** tasks are placed where I have time for them.

**Pre-conditions**: The user is signed in.

**Positive Scenario**:
1. The user chooses student, employee or both.
2. They give working days and hours if they work, their sleep target, getting-ready time and, for night shifts, the time it takes to get home.
3. Cognify uses these in every plan; they can be changed later.

**Negative Scenario**:
1. The hours are incomplete or end before they start.
2. Cognify does not save them and marks the field.
3. The user corrects them.

**Edge Case**:
1. The user works night shifts: hours that cross midnight can be entered as such.

**Acceptance Criteria**:
- [ ] A student is not asked for working hours.
- [ ] For a user who does both, study tasks are not placed in working hours.
- [ ] Changing the profile changes the next plan.
- [ ] Error messages MUST be clear and actionable.

---

#### Story 3.4: Week view

**Feature:** Weekly plan

**As an** employee,
**I want** to see my tasks arranged across the week,
**So that** I find overload before it happens.

**Pre-conditions**: The profile is set and at least one task exists.

**Positive Scenario**:
1. The user opens the week view.
2. Cognify shows each day's commitments, free hours and placed tasks.
3. Tasks are placed before their due dates, work tasks in working hours and study tasks in free study time.

**Negative Scenario**:
1. Work due this week does not fit in the hours available.
2. Cognify names the tasks that do not fit.
3. The user changes a priority, date or hours.

**Edge Case**:
1. A task has no time estimate: a default of 1 hour is used and labelled.

**Acceptance Criteria**:
- [ ] The user can move to later weeks (up to 8), where a task placed in an earlier week is not placed again, and to past weeks (up to 52), which show bookings only.
- [ ] No task is placed over a commitment or past the bedtime.
- [ ] Every unplaced task due this week is listed.
- [ ] Marking a task done removes it from the week.

---

## 6A. Decisions

| ID | Decision | Rationale | Source | Affects | For | Status |
|---|---|---|---|---|---|---|
| Decision 1 | The application is built with Python and React | The builder's chosen languages | Owner, 22 December 2026 | All stories | HLD | Accepted |
| Decision 2 | Calendar events come from Google Calendar or an uploaded calendar file; timetables are uploaded as files or text | Events stay current from Google, and other calendars can still be used | Owner, 22 December 2026 | Story 1.3, 1.4, 1.5, 1.6 | BRS | Accepted |
| Decision 3 | Ranking, placing tasks and bedtime follow fixed rules; the AI model reads notes and answers questions | Rules give the same, checkable answer each time | Analyst | Epic 2, 3 | HLD | Accepted |
| Decision 4 | Each user signs in with a Google account and sees only their own data; the user is a student, an employee or both | Sign-in gives access to the user's calendar | Owner, 22 December 2026 | All stories | BRS | Accepted |
| Decision 5 | Questions about past notes are included | The user needs to find what was agreed | Owner, 22 December 2026 | Story 2.4 | BRS | Accepted |
| Decision 6 | The profile sets how hours are arranged | Students and employees have different free time | Owner, 22 December 2026 | Story 3.1, 3.3, 3.4 | BRS | Accepted |
| Decision 7 | Defaults of 8 hours of sleep, 1 hour to get ready and 1 hour to get home, changeable by the user | A plan needs a starting value | Owner, 22 December 2026 | Story 3.2, 3.3 | BRS | Accepted |
| Decision 8 | The app is submitted as local run steps with a demo video | No hosting is needed | Owner, 22 December 2026 | All stories | HLD | Accepted |
| Decision 9 | Night-shift workers sleep when they get home, and their plan starts when they wake | Their day does not follow office hours | Owner, 22 December 2026 | Story 3.1, 3.2 | BRS | Accepted |
| Decision 10 | Timetables are read from text, files, scans and photographs | Students receive them in all these forms | Owner, 22 December 2026 | Story 1.4 | BRS | Accepted |

---

## 6B. Transition Stories

Not a replacement for an existing system: none.

---

## Appendix 1 — Non-Functional Requirements

| # | NFR | Requirement |
|---|---|---|
| 1 | Throughput | One user; one note processed at a time |
| 2 | Latency | Task list and Today plan within 2 seconds; note extraction within 30 seconds for notes up to 2,000 words |
| 3 | Availability | Runs locally from documented steps; no uptime target |
| 4 | Retention | Notes and tasks are kept until the user deletes them |
| 5 | Recovery — RTO / RPO per scenario | Restarting the app loses no saved data; no recovery from disk loss |
| 6 | Auditability | Each task records its source and when it was created |
| 7 | Idempotency | Repeating an import creates no duplicates |
| 8 | Observability | Failures are logged without note contents or secrets |
| 9 | Data protection | Keys and Google access tokens are kept out of the repository and logs; calendar access is read only; the user is told that notes are sent to the AI model; sample notes contain no real people's details |
| 10 | Region / residency | Data is stored where the app runs; note text is processed wherever the AI model runs |

---

## Appendix 2 — Constraints

- Applications close on Friday 8 January 2027.
- The job spec aims for six to eight hours of work: "A simple app that works beats an ambitious one that does not."
- No money needs to be spent: free tiers or open models.
- The app is submitted with steps to run it locally and a demo video of up to three minutes.
- The repository is public and holds no secrets.
- At least three different sample note sets are in the repository.
- The README covers how to run it, decisions and reasons, how AI was used, one place AI was wrong, and improvements.

---

## Appendix 3 — Assumptions and Risks

### A3.1 Assumptions

- The assessor has a Google account and can be given access to the app. If not, they cannot try it.
- A free AI model tier extracts action items well enough. If not, the review step carries more of the work.
- Timetables can be read from a file or pasted text. Formats differ between universities.

### A3.2 Risks

| Risk | Impact | Mitigation |
|---|---|---|
| The scope exceeds six to eight hours | Unfinished app at the closing date | Build wave 1 first, then Story 3.1 and 3.2; drop later stories if needed |
| The AI model invents an owner or date | Wrong deadlines | Review step, sample notes that omit both, and a check that each date is supported by the text |
| Free AI tiers may use submitted text for training, or limit requests | Privacy exposure or failed demo | Check the terms before choosing; use invented sample notes |
| Timetable layouts vary | Entries read wrongly | User confirms every entry |
| While the Google app is in testing, only listed test users (up to 100) can sign in | The assessor cannot try the app | Add the assessor's address as a test user, or provide a demo video |
| In testing, Google ends each authorisation after seven days | Calendar stops updating | Ask the user to sign in again, keeping their data |
| Google may require verification before the app is opened to the public | Public use is delayed | Stay in testing for this version |

### A3.3 Open Business Questions

None.

---

## Appendix 4 — Glossary

| Term | Meaning |
|---|---|
| Action item | Something to be done, found in a note |
| Task | A confirmed action item, hand-entered item or exam deadline |
| Commitment | A calendar event, class or exam with a fixed time |
| Note | Pasted text such as meeting notes or a voice-note transcript |
| Today plan | The day's ranked tasks, commitments and suggested bedtime |

---

## Appendix 5 — Sign-Off

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Product Owner | Owner | Signed off in session | 2026-12-22 |
| Architect | | | |

---

## Appendix 6 — Document History

| Date | Version | Change (ideally two sentences, at most three) | Commit |
|---|---|---|---|
| 2026-12-22 | 0.1 | First draft from the approved BRS tree. | c673cbf |
| 2026-12-22 | 0.2 | Student portal connection removed from scope. | c673cbf |
| 2026-12-22 | 0.3 | Added the user profile, week view and questions about past notes. | c673cbf |
| 2026-12-22 | 0.4 | Added Google sign-in; calendar events are now read from Google Calendar. | c673cbf |
| 2026-12-22 | 0.5 | Calendar events can also be imported from an uploaded file. | c673cbf |
| 2026-12-22 | 0.6 | Added adding and editing tasks with time estimates, and deleting a note. | c673cbf |
| 2026-12-22 | 0.7 | Set the night-shift sleep rule, scanned timetables and local submission. | c673cbf |
| 2026-12-23 | 0.8 | Added removing an import (Story 1.7). | Remove-import commit |
| 2026-12-23 | 0.9 | Review shows the line each item came from. | Phase 3 commit |
| 2026-12-23 | 0.10 | The week view moves to other weeks. | Phase 2 commit |
| 2026-12-23 | 0.11 | Notes are read in the background. | Phase 4 commit |
| 2026-12-23 | 0.12 | Questions find notes by meaning. | Phase 5 commit |
