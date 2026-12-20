from decimal import Decimal

from app.boq_parser import parse_boq, parse_line


def test_quantity_and_unit_at_end():
    line = parse_line("Soft close hinge - 50 pcs")
    assert line.description == "Soft close hinge"
    assert line.quantity == Decimal("50")
    assert line.unit == "pcs"


def test_quantity_in_the_middle_with_nos():
    line = parse_line("Telescopic channel 18 inch 20 nos")
    assert line.description == "Telescopic channel 18 inch"
    assert line.quantity == Decimal("20")
    assert line.unit == "pcs"


def test_quantity_first_with_sets():
    line = parse_line("10 sets sliding door roller")
    assert line.description == "sliding door roller"
    assert line.quantity == Decimal("10")
    assert line.unit == "set"


def test_mm_is_not_read_as_metres():
    line = parse_line("Handle 128 mm SS 10 pcs")
    assert line.description == "Handle 128 mm SS"
    assert line.quantity == Decimal("10")
    assert line.unit == "pcs"


def test_metres_unit():
    line = parse_line("Wire 5 mtr")
    assert line.description == "Wire"
    assert line.quantity == Decimal("5")
    assert line.unit == "metre"


def test_bullet_numbering_is_removed():
    line = parse_line("2. 15 pcs hinge")
    assert line.description == "hinge"
    assert line.quantity == Decimal("15")


def test_leading_x_quantity():
    line = parse_line("50 x soft close hinge")
    assert line.description == "soft close hinge"
    assert line.quantity == Decimal("50")


def test_trailing_x_quantity():
    line = parse_line("Soft close hinge x 50")
    assert line.description == "Soft close hinge"
    assert line.quantity == Decimal("50")


def test_missing_quantity_is_none():
    line = parse_line("Magic corner unit")
    assert line.description == "Magic corner unit"
    assert line.quantity is None


def test_blank_lines_are_skipped():
    lines = parse_boq("\n   \nHinge 5 pcs\n\n")
    assert len(lines) == 1