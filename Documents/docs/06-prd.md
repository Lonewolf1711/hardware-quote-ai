# Product Requirements Document (v0.1 - Draft)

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

## Core Features (draft, to be prioritised after interviews)
| ID | Feature | Priority |
|----|---------|----------|
| F1 | Upload or paste a BOQ | Must |
| F2 | Parse BOQ into structured line items | Must |
| F3 | Match line items to the product catalog | Must |
| F4 | Generate a draft quote with prices | Must |
| F5 | Staff review and edit before sending | Must |
| F6 | Export the quote (PDF or shareable text) | Should |
| F7 | Flag unmatched or ambiguous items | Should |
| F8 | Quote history | Could |

## Data Needs
- Product catalog: item names, codes, specifications, prices
- Sample BOQs in the formats showrooms actually receive

## Assumptions and Dependencies
Same list as the problem statement; update status after interviews.

## Success Metrics
- Quote turnaround time
- Percentage of BOQ items matched correctly
- Staff edits needed per quote

## Open Questions
- BOQ input formats (decided after interviews)
- Pricing model (decided after interviews)
- Catalog import method (decided after interviews)

## Version History
| Version | Date | Change |
|---------|------|--------|
| 0.1 | ____ | Initial draft before interviews |