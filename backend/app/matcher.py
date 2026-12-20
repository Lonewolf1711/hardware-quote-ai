import re
from typing import Optional

from .models import Product

MATCHED_THRESHOLD = 0.6
REVIEW_THRESHOLD = 0.3
# These thresholds are my starting guesses. Tune them on real BOQs.


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _score(desc_tokens: set[str], product: Product) -> float:
    product_tokens = _tokens(product.name)
    if not desc_tokens or not product_tokens:
        return 0.0
    overlap = len(desc_tokens & product_tokens)
    return 2 * overlap / (len(desc_tokens) + len(product_tokens))  # Dice score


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
        return best_product, "matched"
    if best_score >= REVIEW_THRESHOLD:
        return best_product, "needs_review"
    return None, "unmatched"