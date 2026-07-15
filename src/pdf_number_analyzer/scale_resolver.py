from __future__ import annotations

from decimal import Decimal
import re

from .models import NumericCandidate, PageText, ScaleEvidence
from .policy import SEMANTIC_POLICY, ScalePolicy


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
_LONG_HEADING = re.compile(
    r"\(\s*(?P<unit>dollars?|hours?|pounds?|units?|\$)\s+in\s+"
    r"(?P<scale>thousands?|millions?|billions?|trillions?)\s*\)",
    re.IGNORECASE,
)
_CURRENCY_HEADING = re.compile(
    r"\(\s*\$\s*(?P<scale>thousands?|millions?|billions?|trillions?)\s*\)",
    re.IGNORECASE,
)
_COMPACT_HEADING = re.compile(r"\(\s*\$(?P<scale>[KMBT])\s*\)")


def _multiplier(scale: str) -> Decimal:
    return SCALE_MULTIPLIERS[scale.lower().rstrip("s")]


def _year_like(candidate: NumericCandidate) -> bool:
    value = candidate.raw_value
    return value == value.to_integral_value() and Decimal(1900) <= value <= Decimal(2100)


def _unit_kind(unit: str) -> str:
    normalized = unit.lower().rstrip("s")
    if normalized in {"dollar", "$"}:
        return "currency"
    if normalized == "hour":
        return "time"
    if normalized == "pound":
        return "mass"
    return "count"


def _heading_evidence(
    text: str, source: str, *, allow_compact: bool = True
) -> ScaleEvidence | None:
    match = _LONG_HEADING.search(text)
    if match:
        return ScaleEvidence(
            multiplier=_multiplier(match.group("scale")),
            source=source,
            excerpt=match.group(0),
            unit=_unit_kind(match.group("unit")),
        )
    currency = _CURRENCY_HEADING.search(text)
    if currency:
        return ScaleEvidence(
            multiplier=_multiplier(currency.group("scale")),
            source=source,
            excerpt=currency.group(0),
            unit="currency",
        )
    if allow_compact:
        compact = _COMPACT_HEADING.search(text)
        if compact:
            return ScaleEvidence(
                multiplier=_multiplier(compact.group("scale")),
                source=source,
                excerpt=compact.group(0),
                unit="currency",
            )
    return None


def _leading_page_heading(
    page: PageText, policy: ScalePolicy
) -> tuple[int, ScaleEvidence] | None:
    nonempty_seen = 0
    for line_number, raw_line in enumerate(page.text.splitlines(), start=1):
        line = " ".join(raw_line.split())
        if not line:
            continue
        nonempty_seen += 1
        if nonempty_seen > policy.page_heading_scan_limit:
            break
        evidence = _heading_evidence(line, "page heading", allow_compact=False)
        if evidence:
            return line_number, evidence
    return None


def resolve_scale(
    candidate: NumericCandidate,
    page: PageText,
    policy: ScalePolicy = SEMANTIC_POLICY,
) -> ScaleEvidence | None:
    if candidate.inline_suffix:
        return ScaleEvidence(
            multiplier=_multiplier(candidate.inline_suffix),
            source="inline suffix",
            excerpt=candidate.token,
            unit="currency" if candidate.has_currency_symbol else None,
        )

    following = candidate.line[candidate.end :]
    inline_word = _INLINE_WORD.match(following)
    if inline_word:
        return ScaleEvidence(
            multiplier=_multiplier(inline_word.group(1)),
            source="inline word",
            excerpt=f"{candidate.token}{inline_word.group(0)}".strip(),
            unit="currency" if candidate.has_currency_symbol else None,
        )

    if candidate.is_percentage or _year_like(candidate):
        return None

    line_heading = _heading_evidence(candidate.line[: candidate.start], "line heading")
    if line_heading:
        return line_heading

    # A fully written currency token in narrative prose (for example,
    # "$6,000,000") already expresses base units. Page/table headings apply to
    # unadorned cells, not to such prose amounts.
    if candidate.has_currency_symbol:
        return None

    page_heading = _leading_page_heading(page, policy)
    if page_heading is None:
        return None
    heading_line, evidence = page_heading
    if candidate.line_number < heading_line or not policy.permits(candidate, evidence):
        return None
    return evidence
