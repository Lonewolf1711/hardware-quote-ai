# Hardware Quote AI

A quoting tool for architectural hardware showrooms.

## The Problem
Interior contractors send Bills of Quantities (BOQs) to several showrooms,
often over WhatsApp, in messy formats. Preparing an accurate quote by hand
is slow, and a missed item or a late reply can lose the order.

## The Idea
Read a contractor's BOQ, match items against the showroom's product
database, and produce a draft quote in minutes for staff to review and send.

## Status
**Phase: Prototype (backend).** The problem is documented, but the
assumptions have not yet been validated through showroom interviews.
There is no user interface yet, only an API.

### What works today
- Import a product catalog from CSV
- Parse a pasted BOQ into line items (quantity, unit, description)
- Match line items to catalog products using rule-based text matching
- Flag unmatched and uncertain items instead of dropping them
- Create a draft quote with line totals and a grand total
- Staff review: confirm a match, change the product or quantity, delete a line
- Review gate: a quote cannot be marked reviewed while lines are unresolved
- Export a reviewed quote as plain text
- Automated tests for the parser, matcher and API
- Optional local AI matching (off by default, not yet evaluated)

### Not built yet
- User interface and public website
- Real showroom data and user interviews
- PDF export, authentication, multi-showroom support
- PostgreSQL (the prototype uses SQLite)

## Roadmap
- [x] Repository created
- [x] Problem statement and assumptions
- [x] Interview guide, stakeholder map, charter, PRD, user stories, risk register
- [x] Database design
- [x] Backend API: catalog import, quote creation, review and export
- [x] Automated tests
- [ ] User interviews with showroom owners
- [ ] Evaluate matching on real BOQs
- [ ] Public website
- [ ] Working app

## Repository Structure
| Folder | Contents |
|--------|----------|
| `docs/` | Product and project management documents |
| `backend/` | FastAPI backend, database models, tests |
| `website/` | Public website (planned) |

## Run the Backend Locally
From the `backend` folder, with Python 3.10 or newer:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Then open http://127.0.0.1:8000/docs for the interactive API page.
A sample catalog (dummy data) is in `backend/data/sample_products.csv`.

## Run the Tests

    pip install -r requirements-dev.txt
    pytest

## Tech Stack
Python, FastAPI, SQLAlchemy, SQLite (PostgreSQL planned), pytest.

## Author
Aayushmaan Rajeev Bakshi
GitHub: [Lonewolf1711](https://github.com/Lonewolf1711)