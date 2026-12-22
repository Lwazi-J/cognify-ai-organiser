# Project plan 1: Design of the Cognify AI organiser

**Status**: complete

## Goal

BRS, HLD and LLD for an AI organiser centred on work and study tasks, in an organised folder layout.

## Folder layout

```
cognify-ai-organiser/
├── README.md
├── .gitignore                          keeps logs, snapshots, staging, secrets and the job spec PDF out of Git
├── .claude/
│   ├── plans/project-plan-1/plan.md    this plan
│   ├── logs/                           local only
│   └── staging/                        local only, drafts awaiting approval
└── docs/
    ├── Cognify_BRS.md
    ├── Cognify_UIUX.md
    ├── HLDs/HLD_Cognify.md
    └── LLDs/LLD_cognify-ai-organiser.md
```

Each document file is created when its stage starts. Code folders are decided in the LLD.

## Stages

Each stage starts only after the one before it is approved.

| # | Stage | Output | Gate | Status |
|---|---|---|---|---|
| 1 | Setup | `.gitignore` and folders | Approval of this plan | complete |
| 2 | Discovery | Answers on users, pain points and main feature | Your answers | complete |
| 3 | BRS tree | `.claude/staging/1_brs_tree.md` | You approve the tree | complete |
| 4 | BRS | `docs/Cognify_BRS.md` | You sign off | complete |
| 5 | Screen flows | `docs/Cognify_UIUX.md` | You sign off | complete |
| 6 | HLD | `docs/HLDs/HLD_Cognify.md` | You sign off | complete |
| 7 | LLD | `docs/LLDs/LLD_cognify-ai-organiser.md` | You sign off | complete |

## Sizing (proposed)

The job spec aims for 6 to 8 hours of work, so the documents stay small:

- Template sections are kept, with short entries.
- Two or three epics.
- No second-model adjudication of the BRS tree.
- No presentation decks.
- One LLD for the whole app.

## Not in this plan

Application code, sample notes, the submission README and deployment.
