from __future__ import annotations

from dataclasses import dataclass
import re

from .models import NumericCandidate, ScaleEvidence


_VALUE_IN_PREFIX = re.compile(r"[$€£]?[+-]?\(?\d[\d,.]*\)?%?")


@dataclass(frozen=True, slots=True)
class ScalePolicy:
    """Configurable rules for applying broad table/page scale headings."""

    name: str
    page_heading_scan_limit: int = 6
    incompatible_row_patterns: tuple[tuple[str, tuple[str, ...]], ...] = ()

    def permits(self, candidate: NumericCandidate, evidence: ScaleEvidence) -> bool:
        if evidence.unit is None:
            return True
        # Keep all words before the current value while removing row numbers
        # and earlier table cells. This avoids relying on any particular label.
        label = _VALUE_IN_PREFIX.sub(" ", candidate.line[: candidate.start])
        patterns = dict(self.incompatible_row_patterns).get(evidence.unit, ())
        return not any(re.search(pattern, label, re.IGNORECASE) for pattern in patterns)


# These patterns describe general measurement dimensions, not labels copied
# from the supplied PDF. Projects with different semantics can construct and
# pass their own ScalePolicy without changing extraction or analysis code.
SEMANTIC_POLICY = ScalePolicy(
    name="semantic",
    incompatible_row_patterns=(
        (
            "currency",
            (
                r"\b(?:headcount|strength|workyears?|full[- ]time equivalents?)\b",
                r"\b(?:quantity|number of|count|items?|units?)\b",
                r"\b(?:hours?|days?|years?)\b",
                r"\b(?:percent(?:age)?|rates?|ratio)\b",
            ),
        ),
        (
            "time",
            (
                r"[$€£]|\b(?:revenue|cost|budget|price|dollars?|currency)\b",
                r"\b(?:headcount|strength|quantity|number of|count|items?|units?)\b",
                r"\b(?:percent(?:age)?|rates?|ratio)\b",
            ),
        ),
        (
            "mass",
            (
                r"[$€£]|\b(?:revenue|cost|budget|price|dollars?|currency)\b",
                r"\b(?:hours?|days?|years?|percent(?:age)?|rates?|ratio)\b",
            ),
        ),
    ),
)

# Mechanical interpretation: a structurally scoped heading applies to every
# otherwise eligible number in its table, regardless of row-label semantics.
LITERAL_POLICY = ScalePolicy(name="literal")

POLICIES = {policy.name: policy for policy in (SEMANTIC_POLICY, LITERAL_POLICY)}


def get_policy(name: str) -> ScalePolicy:
    try:
        return POLICIES[name]
    except KeyError as exc:
        raise ValueError(f"Unknown context policy: {name}") from exc
