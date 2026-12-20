# Risk Register

Scoring: Likelihood and Impact are each Low / Medium / High.
These ratings are my initial estimates, to be revised after interviews.

| ID | Risk | Likelihood | Impact | Mitigation | Owner | Status |
|----|------|-----------|--------|------------|-------|--------|
| R1 | Showrooms won't share catalog or price data | Medium | High | Start with a small sample catalog; use anonymised or dummy data for the demo | Me | Open |
| R2 | BOQ formats are too inconsistent for reliable parsing | Medium | High | Collect real samples early; show unparsed lines to staff instead of guessing | Me | Open |
| R3 | AI matches the wrong catalog item | Medium | High | Human review step (US6); show confidence; never auto-send | Me | Open |
| R4 | Can't get enough interviews | Medium | High | Start outreach now; use personal network; offer a free demo | Me | Open |
| R5 | Showrooms won't pay a monthly fee | Unknown | High | Ask about current spend in interviews; test pricing early | Me | Open |
| R6 | Scope creep (building too much too soon) | High | Medium | Keep PRD "Must" list small; website first, app later | Me | Open |
| R7 | Solo project stalls due to limited Python experience | Medium | Medium | Build in small steps; use tutorials and course material | Me | Open |
| R8 | Handling customer or business data insecurely | Low | High | Keep secrets out of the repo (.gitignore); use dummy data in the public repo | Me | Open |

## Review Cadence
Review this register at the end of each phase and after the interviews.
Add new risks as they appear and record the date you closed old ones.