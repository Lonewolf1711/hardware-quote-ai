# Product Requirements Document (v0.2 - Draft)

Status: prototype built; assumptions still unvalidated. Revise after
showroom interviews.

## Overview
A tool that reads a contractor's BOQ, matches items to a showroom's
product catalog, and generates a draft quote for staff review.

## Problem
See docs/01-problem-statement.md.

## Users
- Primary: showroom quoting staff and owners
- Secondary: contractors (receive the quote)

## Goals
- Reduce quote preparation time
- Reduce missed or mismatched items

## Non-Goals
- Payments, invoicing, inventory management

## Features and Status
| ID | Feature | Priority | Status |
|----|---------|----------|--------|
| F1 | Paste or upload a BOQ | Must | Partly done: pasted text via API; file upload not built |
| F2 | Parse BOQ into structured line items | Must | Done (rule-based) |
| F3 | Match line items to the product catalog | Must | Done (rule-based text matching) |
| F4 | Generate a draft quote with prices | Must | Done |
| F5 | Staff review and edit before sending | Must | Done (API only, no UI) |
| F6 | Export the quote | Should | Done as plain text; PDF not built |
| F7 | Flag unmatched or ambiguous items | Should | Done |
| F8 | Quote history | Could | Partly done: fetch a quote by ID; no list view |
| F9 | AI-assisted matching | Could | Optional, off by default, not evaluated |

## Quote Workflow (as built)
1. Import the product catalog from CSV.
2. Create a quote from a pasted BOQ. Each line gets a status:
   matched, needs_review, or unmatched.
3. Staff resolve lines: confirm a match, choose a different product,
   change the quantity, or delete the line. Lines resolved by a person
   become "confirmed".
4. The quote can be marked "reviewed" only when no line is needs_review
   or unmatched.
5. Only a reviewed quote can be exported.
6. Editing a reviewed quote returns it to "draft".

## Data Needs
- Product catalog: item names, codes, specifications, prices
- Sample BOQs in the formats showrooms actually receive
- Current state: only dummy catalog data and invented sample BOQs

## Known Limitations
- Matching is word-overlap based. It handles tidy lines and struggles with
  abbreviations, synonyms and messy WhatsApp text.
- Matching thresholds are initial guesses, not tuned on real data.
- Units are not reconciled: a BOQ line "20 nos" is read as pcs even if the
  catalog sells the item by the pair. Needs showroom input.
- Prices are copied from the catalog at quote time. There is no discount
  or tax handling.
- No user interface, authentication, or multi-showroom support.

## Assumptions and Dependencies
Same list as the problem statement. All five are still unverified.

## Success Metrics
- Quote turnaround time
- Percentage of BOQ items matched correctly
- Staff edits needed per quote

## Open Questions
- BOQ input formats (decide after interviews)
- Pricing model (decide after interviews)
- Catalog import format showrooms can actually provide
- How showrooms handle unit differences (pcs vs pair vs set)

## Version History
| Version | Date | Change |
|---------|------|--------|
| 0.1 | ____ | Initial draft before interviews |
| 0.2 | ____ | Added feature status, workflow, known limitations after prototype |