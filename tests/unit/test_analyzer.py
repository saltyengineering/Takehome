from decimal import Decimal

import pytest

from pdf_number_analyzer.analyzer import AnalysisError, analyze_pages
from pdf_number_analyzer.models import PageText


def test_selects_separate_raw_and_contextual_maxima() -> None:
    result = analyze_pages(
        [
            PageText(1, "Largest literal is $6,000,000."),
            PageText(2, "(Dollars in Millions)\nRevenue 30.5"),
        ]
    )

    assert result.raw_max.candidate.raw_value == Decimal("6000000")
    assert result.contextual_max.adjusted_value == Decimal("30500000.0")
    assert result.highest_value == Decimal("30500000.0")


def test_fails_when_document_has_no_numbers() -> None:
    with pytest.raises(AnalysisError, match="no recognizable numbers"):
        analyze_pages([PageText(1, "No numbers here")])

