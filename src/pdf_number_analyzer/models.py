from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class PageText:
    page_number: int
    text: str


@dataclass(frozen=True, slots=True)
class NumericCandidate:
    token: str
    raw_value: Decimal
    page_number: int
    line: str
    line_number: int
    start: int
    end: int
    inline_suffix: str | None = None
    has_currency_symbol: bool = False
    is_percentage: bool = False


@dataclass(frozen=True, slots=True)
class ScaleEvidence:
    multiplier: Decimal
    source: str
    excerpt: str
    unit: str | None = None


@dataclass(frozen=True, slots=True)
class EvaluatedCandidate:
    candidate: NumericCandidate
    adjusted_value: Decimal
    evidence: ScaleEvidence | None

    @property
    def multiplier(self) -> Decimal:
        return self.evidence.multiplier if self.evidence else Decimal(1)


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    raw_max: EvaluatedCandidate
    contextual_max: EvaluatedCandidate

    @property
    def highest_value(self) -> Decimal:
        return max(self.raw_max.candidate.raw_value, self.contextual_max.adjusted_value)
