import re
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

UNIT_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*"
    r"(pcs|pc|nos|no|sets|set|pairs|pair|mtrs|mtr|metres|metre|meters|meter|boxes|box|m)\b",
    re.IGNORECASE,
)
LEADING_QTY = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*[x×]\s*(.+)$", re.IGNORECASE)
TRAILING_QTY = re.compile(r"^(.+?)\s*[x×]\s*(\d+(?:\.\d+)?)\s*$", re.IGNORECASE)
BULLET = re.compile(r"^\s*(?:\d+[.)]\s+|[-*•]\s+)")

UNIT_CANON = {
    "pcs": "pcs", "pc": "pcs", "nos": "pcs", "no": "pcs",
    "set": "set", "sets": "set",
    "pair": "pair", "pairs": "pair",
    "mtr": "metre", "mtrs": "metre", "metre": "metre", "metres": "metre",
    "meter": "metre", "meters": "metre", "m": "metre",
    "box": "box", "boxes": "box",
}


@dataclass
class ParsedLine:
    original: str
    description: str
    quantity: Optional[Decimal]  # None means no quantity was found
    unit: str


def _clean(text: str) -> str:
    text = re.sub(r"[\-–—:,;|]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_line(raw: str) -> Optional[ParsedLine]:
    original = raw.strip()
    if not original:
        return None

    text = BULLET.sub("", original)

    match = UNIT_PATTERN.search(text)
    if match:
        description = _clean(text[: match.start()] + " " + text[match.end():])
        return ParsedLine(
            original=original,
            description=description,
            quantity=Decimal(match.group(1)),
            unit=UNIT_CANON[match.group(2).lower()],
        )

    match = LEADING_QTY.match(text)
    if match:
        return ParsedLine(original, _clean(match.group(2)), Decimal(match.group(1)), "pcs")

    match = TRAILING_QTY.match(text)
    if match:
        return ParsedLine(original, _clean(match.group(1)), Decimal(match.group(2)), "pcs")

    return ParsedLine(original, _clean(text), None, "pcs")


def parse_boq(raw_boq: str) -> list[ParsedLine]:
    lines = []
    for raw in raw_boq.splitlines():
        parsed = parse_line(raw)
        if parsed:
            lines.append(parsed)
    return lines