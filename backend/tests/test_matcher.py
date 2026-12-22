from decimal import Decimal

from app.matcher import match_product, top_candidates
from app.models import Product


def make_products():
    rows = [
        (1, "HW-001", "Soft close hinge 35mm"),
        (2, "HW-002", "Soft close hinge clip on"),
        (3, "HW-004", "Telescopic channel 18 inch"),
        (4, "HW-005", "Telescopic channel 20 inch"),
        (5, "HW-006", "Tandem box drawer system 450mm"),
    ]
    return [
        Product(id=i, sku=sku, name=name, unit="pcs", price=Decimal("100"))
        for i, sku, name in rows
    ]


def test_clear_match():
    product, status = match_product("Soft close hinge", make_products())
    assert status == "matched"
    assert product.sku == "HW-001"


def test_size_picks_the_right_product():
    product, status = match_product("Telescopic channel 18 inch", make_products())
    assert status == "matched"
    assert product.sku == "HW-004"


def test_other_size_picks_the_other_product():
    product, status = match_product("Telescopic channel 20 inch", make_products())
    assert status == "matched"
    assert product.sku == "HW-005"


def test_partial_overlap_needs_review():
    product, status = match_product("Drawer slide 18 inch", make_products())
    assert status == "needs_review"
    assert product.sku == "HW-004"


def test_unknown_item_is_unmatched():
    product, status = match_product("Magic corner unit", make_products())
    assert status == "unmatched"
    assert product is None


def test_empty_catalog_is_unmatched():
    product, status = match_product("Soft close hinge", [])
    assert status == "unmatched"
    assert product is None


def test_top_candidates_puts_best_first():
    candidates = top_candidates("Telescopic channel 18 inch", make_products(), limit=3)
    assert candidates[0].sku == "HW-004"
    assert len(candidates) == 3


def test_different_size_is_never_auto_matched():
    product, status = match_product("Telescopic channel 22 inch", make_products())
    assert status == "needs_review"


def test_different_mm_size_is_never_auto_matched():
    product, status = match_product("Soft close hinge 45mm", make_products())
    assert status == "needs_review"


def test_measurement_spacing_does_not_matter():
    products = make_products() + [
        Product(
            id=6,
            sku="HW-007",
            name="Cabinet handle 128mm steel",
            unit="pcs",
            price=Decimal("150"),
        )
    ]
    product, status = match_product("Cabinet handle 128 mm steel", products)
    assert status == "matched"
    assert product.sku == "HW-007"