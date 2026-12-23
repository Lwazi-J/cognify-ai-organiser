# Project plan 3: Close the README's open items

**Status**: in progress (phases 1 and 3 committed; 2, 4, 5 and 6 waiting)

## Basis

The "Not built yet" and "What I would improve" lists in `README.md`. The rules of project plan 2 apply.

## Phases

| # | Phase | What is built | Done when | Status |
|---|---|---|---|---|
| 1 | Remove an import | Imports are listed on Calendar and can be removed with the events and exam tasks they added. Entries saved before this change cannot be traced to an import | Removing an import leaves other bookings untouched | done |
| 2 | Other weeks | Previous and next arrows on Week; past weeks show bookings only | Next week shows placed tasks | waiting |
| 3 | Source line in review | Each item shows the line of the note it came from, checked against the note | A quote that is not in the note is not shown | done |
| 4 | Read in the background | "Add note" returns at once; the screen shows progress and then the review | A slow or failed reply loses no text | waiting |
| 5 | Search by meaning | Notes get embeddings from the model provider; Ask matches on meaning as well as words | A question using different words finds the note | waiting |
| 6 | Screen tests | Browser tests of the main flows, run in CI, with stand-ins and no bypass in the app | CI runs them and passes | waiting |

Each phase updates the README, BRS, screens and LLD where they change.

## Open

- None. Deployment was dropped by the owner on 22 December 2026: Cognify runs locally.
