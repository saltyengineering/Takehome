from __future__ import annotations

from decimal import Decimal
import re

from .models import NumericCandidate, PageText, ScaleEvidence


SCALE_MULTIPLIERS = {
    "k": Decimal("1000"),
    "thousand": Decimal("1000"),
    "m": Decimal("1000000"),
    "million": Decimal("1000000"),
    "b": Decimal("1000000000"),
    "billion": Decimal("1000000000"),
    "t": Decimal("1000000000000"),
    "trillion": Decimal("1000000000000"),
}

_INLINE_WORD = re.compile(
    r"^\s*(thousands?|millions?|billions?|trillions?)\b", re.IGNORECASE
)
_HEADING = re.compile(
    r"\(\s*(?P<unit>dollars?|hours?|pounds?|units?|\$)\s+in\s+"
    r"(?P<scale>thousands?|millions?|billions?|trillions?)\s*\)",
    re.IGNORECASE,
)
_COMPACT_HEADING = re.compile(r"\(\s*\$(?P<scale>[KMBT])\s*\)")
_NON_SCALED_LINE = re.compile(
    r"\b(?:"
    r"civilian (?:end strength|workyears|full time equivalents?)|"
    r"military (?:end strengths?|workyears)|"
    r"number of (?:issues|receipts|requisitions)\d*|"
    r"contracts executed\d*|items managed|"
    r"quantity|line number|"
    r"rate change|price change|percent(?:age)?"
    r")\b",
    re.IGNORECASE,
)


def _multiplier(scale: str) -> Decimal:
    return SCALE_MULTIPLIERS[scale.lower().rstrip("s")]


def _year_like(candidate: NumericCandidate) -> bool:
    value = candidate.raw_value
    return value == value.to_integral_value() and Decimal(1900) <= value <= Decimal(2100)


def _heading_evidence(text: str, source: str) -> ScaleEvidence | None:
    match = _HEADING.search(text)
    if match:
        return ScaleEvidence(
            multiplier=_multiplier(match.group("scale")),
            source=source,
            excerpt=match.group(0),
        )
    compact = _COMPACT_HEADING.search(text)
    if compact:
        return ScaleEvidence(
            multiplier=_multiplier(compact.group("scale")),
            source=source,
            excerpt=compact.group(0),
        )
    return None


def resolve_scale(candidate: NumericCandidate, page: PageText) -> ScaleEvidence | None:
    if candidate.inline_suffix:
        return ScaleEvidence(
            multiplier=_multiplier(candidate.inline_suffix),
            source="inline suffix",
            excerpt=candidate.token,
        )

    following = candidate.line[candidate.end :]
    inline_word = _INLINE_WORD.match(following)
    if inline_word:
        return ScaleEvidence(
            multiplier=_multiplier(inline_word.group(1)),
            source="inline word",
            excerpt=f"{candidate.token}{inline_word.group(0)}".strip(),
        )

    if candidate.is_percentage or _year_like(candidate):
        return None

    line_heading = _heading_evidence(candidate.line[: candidate.start], "line heading")
    if line_heading:
        return line_heading

    # A fully written currency token in narrative prose (for example,
    # "$6,000,000") already expresses base units. Page/table headings apply to
    # unadorned cells, not to such prose amounts.
    if candidate.has_currency_symbol or _NON_SCALED_LINE.search(candidate.line):
        return None

    return _heading_evidence(page.text, "page heading")
