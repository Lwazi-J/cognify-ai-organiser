# Project plan 4: Organise the project structure

**Status**: in progress (phase 1 committed; phases 1 and 2 committed; phase 3 committed; phase 4 in progress)

## Goal

A layout a developer can read at a glance: each screen in its own folder, code grouped by role, documents grouped by kind. No change in behaviour.

## Target layout

```
cognify-ai-organiser/
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py, planner.py
│   │   ├── core/        config.py, errors.py, setup_env.py, auth.py
│   │   ├── db/          database.py
│   │   ├── schemas/     request and model shapes, one file per subject
│   │   ├── api/         one route file per subject
│   │   ├── services/    business logic, one file per subject
│   │   └── llm/         client.py
│   ├── tests/
│   │   ├── unit/        planner and note checks
│   │   ├── integration/ API tests
│   │   └── e2e/         browser tests
│   ├── scripts/
│   └── requirements/    base.txt, dev.txt, e2e.txt
├── frontend/
│   └── src/
│       ├── main.tsx
│       ├── app/         App.tsx, navigation, sidebar
│       ├── screens/     sign-in/, today/, week/, tasks/, add-note/, ask/, note/, calendar/, settings/
│       ├── components/  shared pieces
│       ├── api/         one file per subject
│       └── styles/      tokens, base, layout; screen styles sit with their screen
├── docs/
│   ├── README.md        index
│   ├── requirements/    BRS.md
│   ├── design/          UIUX.md, HLD.md, LLD.md
│   └── ai/              ai-log.md
└── samples/
    ├── notes/           the three note sets and results.md
    └── calendar/        .ics, class CSV, exam image
```

## Phases

| # | Phase | Work | Done when | Status |
|---|---|---|---|---|
| 1 | Documents and samples | Move and rename; fix links and the sample script | Every link resolves | done |
| 2 | Screens | Screen folders, split `api.ts` and `styles.css` | Web build and browser tests pass; screens look as before | done |
| 3 | Server | Packages, test folders, requirements folder; fix paths, CI and the demo scripts | All tests and CI pass | done |
| 4 | Clean install | Follow the README on a fresh clone | The app starts | waiting |

## Rules

- Files move with `git mv`, so history is kept.
- Commit after each phase, once the owner has checked it.

## Owner's files in the project folder (never committed)

The job spec PDF, the screenshot and the Google client secret file are not moved or deleted without the owner's say-so.
