# Problem Statement

## Context
Architectural hardware showrooms supply fittings and hardware to interior
contractors. Contractors typically send a Bill of Quantities (BOQ) over
WhatsApp, often in a messy, unstructured format, and often to several
showrooms at once.

## Problem
Preparing an accurate quote from a BOQ is slow and manual. The showroom
that replies first with an accurate quote is believed to be more likely to
win the order. Slow or inaccurate quotes risk lost orders, for example when
a required fitting is missed.

## Target User
- Primary: Showroom owner or quoting staff at an architectural hardware
  showroom (Bengaluru first).
- Secondary: Interior contractors who request quotes.

## Proposed Solution (Hypothesis)
An AI-assisted tool backed by a product database that reads a contractor's
BOQ, matches items to the showroom's catalog, and produces a draft quote in
minutes for staff to review and send.

## Assumptions To Validate
| # | Assumption | How to validate | Status |
|---|------------|-----------------|--------|
| 1 | Quoting from a BOQ takes hours today | Interview 3-5 showrooms | Unverified |
| 2 | Faster quotes win more orders | Interview owners | Unverified |
| 3 | Showrooms will pay a monthly fee | Pricing conversations | Unverified |
| 4 | BOQs can be parsed reliably by AI | Prototype on sample BOQs | Unverified |
| 5 | Showrooms have catalog data in usable form | Ask for sample price lists | Unverified |

## Success Metrics (draft)
- Quote turnaround time (before vs after)
- Quote accuracy (items missed or mismatched)
- Number of showrooms willing to pilot

## Out of Scope (for now)
- Payments and invoicing
- Inventory management
- Mobile app (website first, app later)

## Open Questions
- Which BOQ formats are most common (photo, PDF, Excel, plain text)?
- Who actually prepares quotes in a typical showroom?