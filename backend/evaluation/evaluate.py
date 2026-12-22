"""Evaluate the rule-based parser and matcher against labelled BOQ lines.

Run from the backend folder:
    python -m evaluation.evaluate
    python -m evaluation.evaluate --labels path/to/labels.csv --catalog path/to/catalog.csv
"""
import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

from app.boq_parser import parse_line
from app.matcher import match_product
from app.models import Product

HERE = Path(__file__).resolve().parent
DEFAULT_LABELS = HERE / "sample_boqs.csv"
DEFAULT_CATALOG = HERE.parent / "data" / "sample_products.csv"

OUTCOME_TEXT = {
    "auto_correct": "Auto-matched, correct product",
    "confident_error": "CONFIDENT ERROR (auto-matched wrongly)",
    "review_right": "Flagged for review, right suggestion",
    "review_wrong": "Flagged for review, wrong suggestion",
    "missed": "Left unmatched, but a product was expected",
    "unmatched_correct": "Left unmatched, correctly",
    "review_no_product_expected": "Flagged for review, no product expected",
}


def load_catalog(path):
    products = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), start=1):
            products.append(
                Product(
                    id=i,
                    sku=row["sku"].strip(),
                    name=row["name"].strip(),
                    category=(row.get("category") or "").strip() or None,
                    unit=(row.get("unit") or "pcs").strip(),
                    price=Decimal(row["price"].strip()),
                )
            )
    return products


def load_labels(path):
    labels = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            qty = (row.get("expected_qty") or "").strip()
            labels.append(
                {
                    "boq_line": row["boq_line"].strip(),
                    "expected_sku": (row.get("expected_sku") or "").strip() or None,
                    "expected_qty": Decimal(qty) if qty else None,
                    "expected_unit": (row.get("expected_unit") or "").strip() or None,
                }
            )
    return labels


def classify(expected, predicted, status):
    if expected is not None:
        if status == "matched":
            return "auto_correct" if predicted == expected else "confident_error"
        if status == "needs_review":
            return "review_right" if predicted == expected else "review_wrong"
        return "missed"
    if status == "unmatched":
        return "unmatched_correct"
    if status == "matched":
        return "confident_error"
    return "review_no_product_expected"


def evaluate(labels, products):
    results = []
    for label in labels:
        parsed = parse_line(label["boq_line"])
        if parsed is None:
            continue

        product, status = match_product(parsed.description, products)
        if parsed.quantity is None and status == "matched":
            status = "needs_review"  # same rule as the API: a guessed quantity needs review

        predicted = product.sku if product else None
        results.append(
            {
                "line": label["boq_line"],
                "expected_sku": label["expected_sku"],
                "predicted_sku": predicted,
                "status": status,
                "outcome": classify(label["expected_sku"], predicted, status),
                "qty_ok": parsed.quantity == label["expected_qty"],
                "got_qty": parsed.quantity,
                "expected_qty": label["expected_qty"],
                "unit_checked": label["expected_unit"] is not None,
                "unit_ok": parsed.unit == label["expected_unit"],
                "got_unit": parsed.unit,
                "expected_unit": label["expected_unit"],
            }
        )
    return results


def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "n/a"


def print_report(results):
    total = len(results)
    outcomes = Counter(r["outcome"] for r in results)

    qty_ok = sum(r["qty_ok"] for r in results)
    unit_rows = [r for r in results if r["unit_checked"]]
    unit_ok = sum(r["unit_ok"] for r in unit_rows)

    auto_total = outcomes["auto_correct"] + outcomes["confident_error"]
    expected_rows = [r for r in results if r["expected_sku"] is not None]
    right_product = sum(
        1
        for r in expected_rows
        if r["predicted_sku"] == r["expected_sku"]
        and r["status"] in ("matched", "needs_review")
    )
    needs_human = sum(1 for r in results if r["status"] in ("needs_review", "unmatched"))

    print("=" * 60)
    print("EVALUATION REPORT (rule-based parser + matcher)")
    print("=" * 60)
    print(f"Lines evaluated: {total}\n")

    print("PARSING")
    print(f"  Quantity correct:  {pct(qty_ok, total)}")
    print(f"  Unit correct:      {pct(unit_ok, len(unit_rows))}\n")

    print("MATCHING OUTCOMES")
    for key, text in OUTCOME_TEXT.items():
        print(f"  {text:<46} {outcomes[key]}")
    print()

    print("KEY METRICS")
    print(f"  Confident errors:               {outcomes['confident_error']}  (lower is better; target 0)")
    print(f"  Auto-match precision:           {pct(outcomes['auto_correct'], auto_total)}")
    print(f"  Right product suggested:        {pct(right_product, len(expected_rows))} of lines that have a product")
    print(f"  Lines needing human attention:  {pct(needs_human, total)}")
    print()

    problems = [
        r
        for r in results
        if r["outcome"] in ("confident_error", "review_wrong", "missed")
        or not r["qty_ok"]
        or (r["unit_checked"] and not r["unit_ok"])
    ]
    if problems:
        print("LINES TO LOOK AT")
        for r in problems:
            print(f"- {r['line']}")
            print(
                f"    expected: {r['expected_sku']} | got: {r['predicted_sku']} "
                f"({r['status']}) -> {OUTCOME_TEXT[r['outcome']]}"
            )
            if not r["qty_ok"]:
                print(f"    quantity: expected {r['expected_qty']}, got {r['got_qty']}")
            if r["unit_checked"] and not r["unit_ok"]:
                print(f"    unit: expected {r['expected_unit']}, got {r['got_unit']}")
        print()
    else:
        print("No problem lines.\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", default=str(DEFAULT_LABELS))
    parser.add_argument("--catalog", default=str(DEFAULT_CATALOG))
    args = parser.parse_args()

    products = load_catalog(args.catalog)
    labels = load_labels(args.labels)
    print_report(evaluate(labels, products))


if __name__ == "__main__":
    main()