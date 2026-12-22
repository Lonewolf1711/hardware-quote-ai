import re
from typing import Optional

from .models import Product

MATCHED_THRESHOLD = 0.6
REVIEW_THRESHOLD = 0.3
# These thresholds are my starting guesses. Tune them on real BOQs.

# "128 mm" and "128mm" must be the same token, so measurements are joined.
MEASURE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(mm|cm|inches|inch|degrees|degree|deg|ft|feet)\b"
)
UNIT_ALIASES = {"inches": "inch", "degrees": "degree", "deg": "degree", "feet": "ft"}
TOKEN = re.compile(r"\d+(?:\.\d+)?[a-z]*|[a-z]+")


def _normalize(text: str) -> str:
    def join(match):
        unit = UNIT_ALIASES.get(match.group(2), match.group(2))
        return f"{match.group(1)}{unit}"

    return MEASURE.sub(join, text.lower())


def _tokens(text: str) -> set[str]:
    return set(TOKEN.findall(_normalize(text)))


def _score(desc_tokens: set[str], product: Product) -> float:
    product_tokens = _tokens(product.name)
    if not desc_tokens or not product_tokens:
        return 0.0
    overlap = len(desc_tokens & product_tokens)
    return 2 * overlap / (len(desc_tokens) + len(product_tokens))  # Dice score


def _has_size_conflict(desc_tokens: set[str], product: Product) -> bool:
    """True if the BOQ line asks for a number or size the product doesn't have."""
    product_tokens = _tokens(product.name)
    wanted = {t for t in desc_tokens if t[0].isdigit()}
    return bool(wanted - product_tokens)


def rank_products(
    description: str, products: list[Product]
) -> list[tuple[float, Product]]:
    desc_tokens = _tokens(description)
    scored = [(_score(desc_tokens, p), p) for p in products]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored


def top_candidates(
    description: str, products: list[Product], limit: int = 30
) -> list[Product]:
    return [p for _, p in rank_products(description, products)[:limit]]


def match_product(
    description: str, products: list[Product]
) -> tuple[Optional[Product], str]:
    ranked = rank_products(description, products)
    if not ranked:
        return None, "unmatched"

    best_score, best_product = ranked[0]
    if best_score >= MATCHED_THRESHOLD:
        if _has_size_conflict(_tokens(description), best_product):
            return best_product, "needs_review"  # different size: a human must decide
        return best_product, "matched"
    if best_score >= REVIEW_THRESHOLD:
        return best_product, "needs_review"
    return None, "unmatched"