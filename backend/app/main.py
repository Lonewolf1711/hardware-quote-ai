import csv
import io
from decimal import Decimal, InvalidOperation

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models
from .ai_matcher import ai_available, ai_match
from .boq_parser import parse_boq
from .database import Base, engine, get_db
from .matcher import match_product, top_candidates
from .schemas import ProductOut, QuoteCreate, QuoteOut

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Hardware Quote AI")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/products/import")
async def import_products(
    file: UploadFile = File(...), db: Session = Depends(get_db)
):
    text = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    required = {"sku", "name", "unit", "price"}
    columns = {c.strip().lower() for c in (reader.fieldnames or [])}
    if not required.issubset(columns):
        raise HTTPException(
            status_code=400,
            detail="CSV needs columns: sku, name, category, unit, price",
        )

    created = updated = 0
    errors = []

    for line_no, raw in enumerate(reader, start=2):
        row = {k.strip().lower(): (v or "").strip() for k, v in raw.items() if k}

        if not row.get("sku") or not row.get("name"):
            errors.append(f"Row {line_no}: missing sku or name")
            continue
        try:
            price = Decimal(row.get("price", ""))
        except InvalidOperation:
            errors.append(f"Row {line_no}: invalid price")
            continue

        product = db.scalar(
            select(models.Product).where(models.Product.sku == row["sku"])
        )
        if product is None:
            db.add(
                models.Product(
                    sku=row["sku"],
                    name=row["name"],
                    category=row.get("category") or None,
                    unit=row.get("unit") or "pcs",
                    price=price,
                )
            )
            db.flush()
            created += 1
        else:
            product.name = row["name"]
            product.category = row.get("category") or None
            product.unit = row.get("unit") or "pcs"
            product.price = price
            updated += 1

    db.commit()
    return {"created": created, "updated": updated, "errors": errors}


@app.get("/products", response_model=list[ProductOut])
def list_products(db: Session = Depends(get_db)):
    return list(db.scalars(select(models.Product).order_by(models.Product.sku)))


def to_quote_out(quote: models.Quote) -> QuoteOut:
    out = QuoteOut.model_validate(quote)
    total = Decimal("0")
    for out_line, line in zip(out.lines, quote.lines):
        if line.unit_price is not None:
            out_line.line_total = line.quantity * line.unit_price
            total += out_line.line_total
    out.total = total
    return out


@app.post("/quotes", response_model=QuoteOut)
def create_quote(payload: QuoteCreate, db: Session = Depends(get_db)):
    parsed_lines = parse_boq(payload.raw_boq)
    if not parsed_lines:
        raise HTTPException(status_code=400, detail="BOQ is empty")

    products = list(db.scalars(select(models.Product)))
    if not products:
        raise HTTPException(
            status_code=400,
            detail="No products loaded. Import a catalog with POST /products/import first.",
        )

    quote = models.Quote(
        customer_name=payload.customer_name,
        raw_boq=payload.raw_boq,
        status="draft",
    )
    db.add(quote)

    for parsed in parsed_lines:
        product, status = match_product(parsed.description, products)

        # Ask the AI only about lines the rules could not match confidently.
        # This is skipped entirely while AI_PROVIDER=none.
        if status != "matched" and ai_available():
            candidates = top_candidates(parsed.description, products, limit=30)
            ai_product, reason = ai_match(parsed.description, candidates)
            print(
                f"AI: '{parsed.description}' -> "
                f"{ai_product.sku if ai_product else None} ({reason})"
            )
            if ai_product is not None:
                product, status = ai_product, "needs_review"  # AI picks are always reviewed

        quantity = parsed.quantity if parsed.quantity is not None else Decimal("1")
        if parsed.quantity is None and status == "matched":
            status = "needs_review"  # quantity was guessed, so a human must check

        quote.lines.append(
            models.QuoteLine(
                original_text=parsed.original,
                product_id=product.id if product else None,
                quantity=quantity,
                unit=parsed.unit,
                unit_price=product.price if product else None,
                match_status=status,
            )
        )

    db.commit()
    db.refresh(quote)
    return to_quote_out(quote)


@app.get("/quotes/{quote_id}", response_model=QuoteOut)
def get_quote(quote_id: int, db: Session = Depends(get_db)):
    quote = db.get(models.Quote, quote_id)
    if quote is None:
        raise HTTPException(status_code=404, detail="Quote not found")
    return to_quote_out(quote)