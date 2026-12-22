# Database Design (v0.2)

Implemented with SQLAlchemy on SQLite for the prototype. PostgreSQL is
planned later.

## Tables

### products
The showroom's catalog.
| Column | Type | Notes |
|--------|------|-------|
| id | integer, PK | |
| sku | text, unique | Showroom's item code |
| name | text | Item description |
| category | text, nullable | e.g. hinges, handles |
| unit | text | pcs, set, pair, etc. |
| price | decimal | Per unit |

### quotes
One row per contractor request.
| Column | Type | Notes |
|--------|------|-------|
| id | integer, PK | |
| customer_name | text, nullable | Contractor name |
| status | text | draft or reviewed |
| raw_boq | text | Original BOQ text as received |
| created_at | datetime | |

### quote_lines
One row per line in a quote.
| Column | Type | Notes |
|--------|------|-------|
| id | integer, PK | |
| quote_id | integer, FK to quotes | |
| original_text | text | The BOQ line as written |
| product_id | integer, FK to products, nullable | Null means no product chosen |
| quantity | decimal | |
| unit | text | |
| unit_price | decimal, nullable | Copied from product at quote time |
| match_status | text | See below |

## Status Values
**quotes.status**
- `draft`: new or edited, not yet reviewed
- `reviewed`: all lines resolved; can be exported
- A "sent" status is not implemented yet

**quote_lines.match_status**
- `matched`: rules matched the line with high confidence
- `needs_review`: uncertain match, or quantity was guessed
- `unmatched`: no suitable product found
- `confirmed`: a person approved the match or chose the product

## Relationships
- One quote has many quote_lines
- One product can appear in many quote_lines
- A quote_line may have no product, so nothing is silently dropped

## Design Decisions
- raw_boq and original_text are stored so every matching step can be audited.
- unit_price is copied onto the line so later catalog price changes do not
  alter old quotes.
- A quote can only be reviewed when no line is needs_review or unmatched.
- Editing any line resets the quote to draft.

## Known Gaps
- No unit conversion between BOQ units and catalog units
- No audit log of who changed what
- No showroom/tenant table (single showroom only)

## Later
- Move from SQLite to PostgreSQL
- Add a showroom table if more than one showroom is supported
- Add indexes and better search on product names