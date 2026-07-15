from __future__ import annotations

from pathlib import Path

from .models import AnalysisResult, EvaluatedCandidate, PageText
from .number_parser import parse_pages
from .pdf_reader import extract_pages
from .policy import SEMANTIC_POLICY, ScalePolicy
from .scale_resolver import resolve_scale


class AnalysisError(ValueError):
    """Raised when no numerical candidates can be analyzed."""


def analyze_pages(
    pages: list[PageText], policy: ScalePolicy = SEMANTIC_POLICY
) -> AnalysisResult:
    page_lookup = {page.page_number: page for page in pages}
    candidates = parse_pages(pages)
    if not candidates:
        raise AnalysisError("Document contains no recognizable numbers")

    evaluated: list[EvaluatedCandidate] = []
    for candidate in candidates:
        evidence = resolve_scale(candidate, page_lookup[candidate.page_number], policy)
        multiplier = evidence.multiplier if evidence else 1
        evaluated.append(
            EvaluatedCandidate(
                candidate=candidate,
                adjusted_value=candidate.raw_value * multiplier,
                evidence=evidence,
            )
        )

    raw_max = max(evaluated, key=lambda item: item.candidate.raw_value)
    contextual_max = max(evaluated, key=lambda item: item.adjusted_value)
    return AnalysisResult(raw_max=raw_max, contextual_max=contextual_max)


def analyze_pdf(
    path: str | Path, policy: ScalePolicy = SEMANTIC_POLICY
) -> AnalysisResult:
    return analyze_pages(extract_pages(path), policy)
