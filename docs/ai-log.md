# How AI was used

Notes for the README: what AI did, and where it was wrong.

| Date | What happened | What was done |
|---|---|---|
| 2026-12-22 | An AI assistant (Claude Code) drafted the BRS, screens, HLD, LLD and phase 1 code; the owner set scope and approved each stage | |
| 2026-12-22 | The AI's first bedtime rule would have suggested 05:00 for someone whose first class is at 14:00 | Wake time capped at 07:00 |
| 2026-12-22 | The AI's screens had no field to mark a task as work or study, which the planner needs | Field added to the review and task screens |
| 2026-12-22 | A scripted edit by the AI broke the bold text in two stories | Found on checking the output and fixed |
| 2026-12-22 | The AI's model client failed on every real request (the connection closed before sending); tests with a stand-in model all passed | Found by testing with the real model; the client is now kept open for the request |
| 2026-12-22 | The AI picked a model from the documentation that took 151 seconds because it was overloaded | Timed alternatives and switched to one that answered in 4 seconds; limited retries |
| 2026-12-22 | The AI's first screen design was functional but plain | The owner asked for a redesign around the same logo and colours |
| 2026-12-22 | The AI's Today plan followed its rules but put forward a work task after work hours and blamed bedtime | Found on a screenshot with demo data; the screen now leads with what can be started and says work tasks are waiting |
| 2026-12-22 | The AI's owner check removed a correct owner from a transcript ("Priya: ... I'll review it"), so another person's task became the user's | Found by running the sample notes through the real model; the check now reads speaker labels, with a test |
| 2026-12-22 | The AI added the logo watermark, but it was painted under the page background and could not be seen | Found on screenshots; the background rule that covered it was removed |
