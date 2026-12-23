# Cognify High Level Design Version 1.0

**Status:** Signed off

## 1. Introduction

This document is the reference for the technical design of Cognify, an AI organiser for people who study, work or both. The solution is a React web application and a Python API with a SQLite database. It depends on Google sign-in, the Google Calendar API and a large language model provider.

Scope: the whole solution, built in one repository, `cognify-ai-organiser`, and detailed in one LLD.

The design follows the delivery lifecycle BRS, screen design, HLD, LLD, build. The BRS and screen design are complete. Logo and high-fidelity screen renders are not part of this design.

## 2. Business Requirements Overview

Commitments are spread across calendars, timetables, meeting notes and memory. The pain points are missed deadlines, not knowing what to do first and forgetting what was agreed. The scope is capturing tasks and commitments, keeping them in one place, planning the day and week, and suggesting when to sleep.

## 3. Business Ask

A signed-in user pastes messy notes and receives a summary and action items, brings in calendar events and timetables, and sees one ranked plan with a reason for each task and a suggested bedtime. Nothing read by the AI model is saved until the user confirms it, and no owner or date is invented.

## 4. User Stories

| US # | Epic | User Story | Test Scenario(s) |
|---|---|---|---|
| 1.1 | 1 | Paste notes and get a summary and action items | A note without an owner or date yields empty fields |
| 1.2 | 1 | Review extracted items before saving | Removed items never appear in the task list |
| 1.3 | 1 | See Google Calendar events | Two refreshes create no duplicates |
| 1.4 | 1 | Add class and exam timetables | An entry without a date is not saved |
| 1.5 | 1 | Sign in with Google | One user cannot read another's data |
| 1.6 | 1 | Import a calendar file | Importing twice changes nothing |
| 2.1 | 2 | See all tasks in one list | An open task past its due date shows as overdue |
| 2.2 | 2 | Group tasks by module or project | Renaming a group keeps its tasks |
| 2.3 | 2 | Open the note a task came from | The note text is unchanged |
| 2.4 | 2 | Ask about past notes | An uncovered question returns "not found" |
| 2.5 | 2 | Add or edit a task and its estimate | A changed estimate changes the plan |
| 2.6 | 2 | Delete a note | Its tasks remain |
| 3.1 | 3 | See a ranked Today plan with reasons | Same data gives the same order |
| 3.2 | 3 | Get a suggested bedtime | First commitment 08:00 gives 23:00 |
| 3.3 | 3 | Set profile and hours | Study tasks avoid working hours |
| 3.4 | 3 | See the week | Tasks that do not fit are listed |

## 5. Contextual Design

```mermaid
flowchart LR
    U(["5.0.1 «Human actor»<br/>User"])
    subgraph D1["D1 — Cognify"]
        W["5.0.2 «Web app»<br/>cognify-web"]
        A["5.0.3 «REST API»<br/>cognify-api"]
        DB[("5.0.4 «SQLite»<br/>cognify-db")]
    end
    G[["5.0.5 «SaaS»<br/>Google sign-in"]]
    C[["5.0.6 «SaaS»<br/>Google Calendar"]]
    L[["5.0.7 «SaaS»<br/>Language model"]]
    U -->|"1 use"| W
    W -->|"2 HTTPS /v1"| A
    A -->|"3 read, write"| DB
    A -->|"4 OAuth"| G
    A -->|"5 read events"| C
    A -->|"6 extract, answer"| L
    classDef own fill:#e0e7ff,stroke:#4338ca,color:#1f2937
    classDef ext fill:#fef3c7,stroke:#92400e,color:#1f2937
    class W,A,DB own
    class G,C,L ext
```

*Figure 5: Cognify, its user and the three services it depends on.*

### 5.1. Components

1. The user works in **cognify-web**, which holds no secrets and calls only cognify-api.
2. **cognify-api** signs the user in, applies every business rule and builds the plans.
3. **cognify-db** stores each user's notes, tasks, commitments and encrypted Google tokens.
4. **Google** identifies the user and supplies calendar events, read only.
5. The **language model** reads notes and timetables and answers questions. It ranks and schedules nothing.

#### 5.1.1 Front end

```mermaid
flowchart LR
    subgraph D2["D2 — cognify-web"]
        R["5.1.1.1 Router and session guard"]
        P["5.1.1.2 Screens: Today, Week, Tasks,<br/>Add note, Ask, Calendar, Settings"]
        H["5.1.1.3 API client"]
    end
    R -->|"1 show"| P
    P -->|"2 call"| H
    H -->|"3 /v1 with session cookie"| API["5.1.1.4 cognify-api"]
    classDef own fill:#e0e7ff,stroke:#4338ca,color:#1f2937
    class R,P,H,API own
```

#### 5.1.2 Back end

```mermaid
flowchart LR
    subgraph S["D3 — Source"]
        WEB["5.1.2.1 cognify-web"]
    end
    subgraph M["D4 — Mediation"]
        RT["5.1.2.2 Routes and session"]
    end
    subgraph B["D5 — Backend"]
        AU["5.1.2.3 Auth"]
        NT["5.1.2.4 Notes and ask"]
        TK["5.1.2.5 Tasks"]
        IM["5.1.2.6 Calendar and imports"]
        PL["5.1.2.7 Planner"]
        LM["5.1.2.8 Model client"]
        DB[("5.1.2.9 cognify-db")]
    end
    WEB -->|"1"| RT
    RT --> AU & NT & TK & IM & PL
    NT -->|"2"| LM
    IM -->|"3"| LM
    AU & NT & TK & IM -->|"4"| DB
    PL -->|"5 read"| DB
    classDef own fill:#e0e7ff,stroke:#4338ca,color:#1f2937
    class WEB,RT,AU,NT,TK,IM,PL,LM,DB own
```

#### 5.1.3 State machines

| # | Entity | State machine |
|---|---|---|
| 1 | Note | Drawn below |
| 2 | Import | Drawn below |
| 3 | Task | Drawn below; "overdue" is derived from the due date and is not a state |

```text
Note
[*] --0 START--> 1 RECEIVED --1 EXTRACTING, success--> 2 EXTRACTED --2 user confirms--> 3 CONFIRMED
                 1 RECEIVED --3 EXTRACTING, failure--> 4 FAILED --4 user retries--> 1 RECEIVED
Any state --5 user deletes--> [*]

Import
[*] --0 START--> 1 PREVIEW --1 user confirms--> 2 IMPORTED --> [*]
                 1 PREVIEW --2 user cancels--> 3 DISCARDED --> [*]

Task
[*] --0 confirmed or typed--> 1 OPEN --1 user ticks--> 2 DONE
                              1 OPEN <--2 user reopens-- 2 DONE
```

### 5.2. Process

| # | Process | Trigger | Classification | Where |
|---|---|---|---|---|
| 1 | Sign in and set up | First visit | Mandatory | 5.2.1 |
| 2 | Note to tasks | User pastes a note | Optional | 5.2.2 |
| 3 | Bring in commitments | User opens the calendar or uploads a file | Optional | 5.2.3 |
| 4 | Plan the day and week | User opens Today or Week | Mandatory | 5.2.4 |
| 5 | Ask about notes | User asks a question | Optional | 5.2.5 |

#### 5.2.1 Sign in and set up
1. The user signs in with Google and may allow calendar access.
2. A new user says whether they study, work or both, and gives working hours, sleep target and getting-ready time.

#### 5.2.2 Note to tasks
1. The note is saved as received.
2. The model returns a summary and candidate items.
3. Dates and owners that the note's words do not support are cleared.
4. The user corrects, adds or removes items and confirms; the confirmed items become tasks.

#### 5.2.3 Bring in commitments
1. Google events are read and replace the earlier Google events.
2. An uploaded calendar file or timetable, including a scan or photograph, is read and previewed.
3. The user confirms; an exam also becomes a study task due at the exam time.

#### 5.2.4 Plan the day and week
1. Open tasks owned by the user are ranked.
2. Free time is worked out from commitments, working hours and bedtime.
3. Tasks are placed in rank order; those that do not fit are named.

**Ranking.** Tasks are ordered by urgency band, then priority, then due date, then age.

| # | Band | Reason shown |
|---|---|---|
| 1 | Overdue | "Overdue by n days" |
| 2 | Due today | "Due today" |
| 3 | Due within 2 days, or an exam in the same group within 7 days | "Due <day>" or "Exam on <day>" |
| 4 | Due later | "Due <date>" |
| 5 | No date | "No date" |

**Bedtime.** Wake time is the earlier of 07:00 and tomorrow's first commitment less the getting-ready time. Bedtime is wake time less the sleep target. With an 08:00 class and default settings the bedtime is 23:00.

**Night shift.** A shift that crosses midnight is followed by sleep: it starts when the user is home (shift end plus time to get home) and lasts the sleep target. The day's plan starts on waking and ends when the user must get ready for the next shift. A commitment inside the sleep time is shown as a clash.

#### 5.2.5 Ask about notes
1. The notes most relevant to the question are found by meaning (embeddings) and by matching words.
2. The model answers only from them and names the notes used.
3. An answer that names no found note is replaced by "Not found in your notes".

## 6. Component List

| # | Existing/ New/ Change | Protocol | Component name | Repo | LLD | Epic/ Phase | User Story # | Description |
|---|---|---|---|---|---|---|---|---|
| 1 | New | Web | «Web app» cognify-web | cognify-ai-organiser | LLD_cognify-ai-organiser | 1 | All | React screens |
| 2 | New | REST | «REST API» cognify-api | cognify-ai-organiser | LLD_cognify-ai-organiser | 1 | All | Python API and planner |
| 3 | New | SQL | «SQLite» cognify-db | cognify-ai-organiser | LLD_cognify-ai-organiser | 1 | All | Per-user data |
| 4 | Existing | OAuth 2.0 | Google sign-in | — (managed service) | LLD_cognify-ai-organiser | 1 | 1.5 | Identity and consent |
| 5 | Existing | REST | Google Calendar API | — (managed service) | LLD_cognify-ai-organiser | 1 | 1.3 | Read events |
| 6 | Existing | REST | Gemini API | — (managed service) | LLD_cognify-ai-organiser | 1 | 1.1, 1.4, 2.4 | Read notes, answer questions |

### 6.1. Reuse evidence

| # | Component | Existing path or system reused | Alternative considered | Configuration or extension decision | Search coverage |
|---|---|---|---|---|---|
| 1 | cognify-web | React component ecosystem | An off-the-shelf task manager | It cannot express the planning and sleep rules | This repository |
| 2 | cognify-api | Google client libraries, calendar file and recurrence libraries | An automation platform | The submission must show the builder's own code | This repository |
| 3 | cognify-db | SQLite | A hosted database | A single file needs no setup for an assessor | This repository |

The repository is a standalone public submission and takes no code from other repositories.

## 7. HATEOAS Paths

| # | Repo | Name | Path | Method | Returns | Auth group(s) | Used by screens |
|---|---|---|---|---|---|---|---|
| 1 | cognify-ai-organiser | Start sign-in | /auth/login | GET | 302 to Google | Anyone | Sign in |
| 2 | | Sign-in return | /auth/callback | GET | 302 to app, sets session | Anyone | Sign in |
| 3 | | Sign out | /auth/logout | POST | 204 | User | Settings |
| 4 | | Current user | /v1/me | GET | 200 user, profile, calendar status | User | All |
| 5 | | Save profile | /v1/profile | PUT | 200 profile | User | Setup, Settings |
| 6 | | Add note | /v1/notes | POST | 202 note id; read in the background | User | Add note |
| 7 | | Retry note | /v1/notes/{id}/extract | POST | 202 note id | User | Add note |
| 7a | | Reading progress | /v1/notes/{id}/reading | GET | 200 status and candidates | User | Add note |
| 8 | | Confirm items | /v1/notes/{id}/confirm | POST | 201 tasks | User | Review items |
| 9 | | Read note | /v1/notes/{id} | GET | 200 note | User | Source note |
| 10 | | Delete note | /v1/notes/{id} | DELETE | 204 | User | Source note |
| 11 | | List tasks | /v1/tasks | GET | 200 tasks | User | Tasks |
| 12 | | Add task | /v1/tasks | POST | 201 task | User | Tasks |
| 13 | | Change task | /v1/tasks/{id} | PATCH | 200 task | User | Today, Tasks |
| 14 | | Rename group | /v1/groups/{name} | PATCH | 200 count | User | Tasks |
| 15 | | Preview import | /v1/imports | POST | 201 preview | User | Calendar |
| 16 | | Confirm import | /v1/imports/{id}/confirm | POST | 201 commitments | User | Review import |
| 17 | | Cancel import | /v1/imports/{id} | DELETE | 204 | User | Review import |
| 18 | | Refresh calendar | /v1/calendar/refresh | POST | 200 counts and time read | User | Calendar |
| 19 | | Today plan | /v1/plan/today | GET | 200 plan | User | Today |
| 20 | | Week plan | /v1/plan/week | GET | 200 plan | User | Week |
| 21 | | Ask | /v1/questions | POST | 200 answer and sources | User | Ask |

| # | Relation | Present on | Points to |
|---|---|---|---|
| 1 | `self` | every resource | the resource's own path |
| 2 | `source` | a task from a note that still exists | the note |
| 3 | `confirm` | an extracted note, a previewed import | its confirm path |

## 8. Messaging and notifications

Not applicable: the application sends no email or notifications, and has no operations team.

## 9. NFRs

| Stats | Value |
|---|---|
| Time To First Token (TTFT) | Not applicable: responses are not streamed |
| Time To Last Token (TTLT) | Within 30 seconds for a 2,000-word note |
| GenAI Conversation duration | Not applicable: single request and answer |
| Max Backend API Response times | 2 seconds, excluding model and Google calls |
| Expected Monthly Customers | Up to 100 Google test users |
| Max Tokens per conversation | Note input limited to 2,000 words |
| Monthly cost estimate | Zero on free tiers |
| Response times per API | Plans and task list within 2 seconds |

## 10. Risks and mitigations

| Risk | Mitigation |
|---|---|
| The model invents an owner or date | Server checks the quoted words; user confirms |
| A note contains instructions to the model | The model has no tools; output is validated against a fixed shape |
| Free model tier uses submitted text to improve the provider's products | Screen says notes are sent to the model; sample notes are invented |
| Free tier limits or model changes | Model name is configuration; provider sits behind one interface |
| Google testing status limits users to listed testers and ends authorisation after seven days | Add testers; ask users to sign in again without losing data |
| The assessor cannot sign in | Add the assessor as a test user; submit a demo video |
| A scan or photograph is read wrongly | Unreadable entries are flagged; user confirms every entry |

## 11. Tagging

### 11.1. Company Specific Tags

Not applicable: no cloud resources are tagged.

## 12. Governance

### 12.1. Cost Estimation

South African rand; zero spend, free tiers only.

#### 12.1.1. Assumptions

| # | Assumption | Value |
|---|---|---|
| 1 | Users | Up to 100 |
| 2 | Hosting | The user's or assessor's own machine, from documented steps, with a demo video |

#### 12.1.2. Monthly cost — production

| # | Service | Configuration | Monthly quantity | Rate | Cost |
|---|---|---|---|---|---|
| 12.1.2.1 | Google sign-in and Calendar | Testing status | Within quota | Free | R0 |
| 12.1.2.2 | Gemini API | Free tier | Within limits | Free | R0 |
| | **Production total** | | | | **R0** |

#### 12.1.3. Monthly cost — non-production

| Environment | Basis | Monthly | Annual |
|---|---|---|---|
| Local | Same free tiers | R0 | R0 |

### 12.2. Cost Saving Decisions

| # | Decision | Worth |
|---|---|---|
| 12.2.1 | SQLite in place of a hosted database | A database hosting fee |

### 12.3. Monitoring Dashboards

Not applicable: application logs are read on the machine that runs it.

### 12.4. Troubleshooting Playbook

#### 12.4.1. Slow/Lost transaction tracing

Each request carries a request ID that appears in the logs and in error messages shown to the user.

## 13. Business Error Handling

Invalid input and rule breaches return a 4xx response naming the field and what to do. They are logged only in debug mode.

## 14. Technical Error Handling

Failures of Google or the model return a 502 response with a plain message; stored data is kept. Errors are logged with the request ID, without note text or tokens.

## 15. Disaster Recovery

| | Decision/Value | Reason |
|---|---|---|
| Solution Criticality | Low | Personal organiser |
| BCP Impact analysis | A user loses their plan until restart | No business depends on it |
| BCP Risk assessment | Loss of the database file | Accepted for this version |
| BCP Cost Considerations | None | No standby |
| Average Cost Per second of outage | Zero | No revenue |
| RTO | Restart of the application | |
| RPO | Last save; none after disk loss | |
| DR Strategy | Copy of the database file | |
| Multi-region DR | None | |

## 16. Security

- Sign-in uses Google OAuth 2.0 with state and PKCE; no password is seen or stored.
- Calendar permission is read only and can be declined.
- The session is an HttpOnly, SameSite cookie; it is marked Secure outside localhost.
- Changing requests must carry an application header, which blocks cross-site form posts.
- Every query is filtered by the signed-in user.
- Google tokens are encrypted at rest; keys come from environment variables and are not committed.
- Uploads are limited to 5 MB and to CSV, text, PDF, JPG, PNG and calendar files.
- Traffic is HTTPS outside localhost.

## 17. Signoff

| Signatory name | Role | Feedback | Status |
|---|---|---|---|
| Owner | Product Owner | Signed off in session, 2026-12-22 | **Approved** |

## 18. TBC (To be confirmed)

None.

## 19. Definition of Terms

| Term | Definition |
|---|---|
| Task | A confirmed action item, typed item or exam deadline |
| Commitment | A calendar event, class or exam with a fixed time |
| Model | The large language model that reads notes |
| OAuth | The protocol by which Google grants access |
| PKCE | An extra check that protects the sign-in exchange |

## 20. Appendices

None.

---

## Appendix — HLD Taste Rules

| # | Rule | Description |
|---|---|---|
| 1 | Diagram completeness | Diagrams carry styling and numbering |
| 2 | Standalone document | No links to other files |
| 3 | No silent omission | Every section is filled, marked not applicable, or listed to be confirmed |

---

## Appendix — Document History

| Date | Version | Change (ideally two sentences, at most three) | Commit |
|---|---|---|---|
| 2026-12-22 | 1.0 | First draft. | c673cbf |
| 2026-12-23 | 1.1 | Notes are read in the background. | Phase 4 commit |
| 2026-12-23 | 1.2 | Questions find notes by meaning. | Phase 5 commit |
