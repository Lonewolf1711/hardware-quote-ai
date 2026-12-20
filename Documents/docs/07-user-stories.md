# User Stories (v0.1 - Draft)

Format: As a [user], I want [goal] so that [benefit].
IDs link to features in docs/06-prd.md.

## Epic 1: BOQ Input
**US1 (F1)** As a quoting staff member, I want to paste or upload a
contractor's BOQ so that I don't retype it.
- Acceptance criteria:
  - I can paste plain text into the tool
  - I can upload a file (formats to be decided after interviews)
  - The tool confirms the BOQ was received

**US2 (F2)** As a quoting staff member, I want the BOQ converted into
structured line items so that each item can be matched to the catalog.
- Acceptance criteria:
  - Each line shows item description, quantity and unit
  - Lines the tool could not understand are highlighted

## Epic 2: Matching and Quoting
**US3 (F3)** As a quoting staff member, I want each line item matched to a
catalog product so that prices are filled in automatically.
- Acceptance criteria:
  - Each matched line shows the catalog item and its price
  - I can change a match if it is wrong

**US4 (F7)** As a quoting staff member, I want unmatched or ambiguous items
flagged so that nothing is silently missed.
- Acceptance criteria:
  - Unmatched items appear in a separate list
  - The tool never drops an item without showing it

**US5 (F4)** As a quoting staff member, I want a draft quote generated with
quantities, prices and a total so that I can send it quickly.
- Acceptance criteria:
  - Quote shows line totals and a grand total
  - Totals recalculate when I edit quantities or prices

## Epic 3: Review and Output
**US6 (F5)** As a showroom owner, I want staff to review and edit the draft
before it goes out so that errors don't reach the contractor.
- Acceptance criteria:
  - Every line is editable
  - A quote cannot be marked "ready" until reviewed

**US7 (F6)** As a quoting staff member, I want to export the quote so that I
can send it to the contractor.
- Acceptance criteria:
  - Export format decided after interviews (PDF or shareable text)

## Epic 4: Catalog Management
**US8** As a showroom owner, I want to load my product list and prices so
that quotes use my real catalog.
- Acceptance criteria:
  - I can import a product list (format decided after interviews)
  - I can update prices

## Priority Note
Re-order after interviews. Stories tied to "Must" features in the PRD come
first.