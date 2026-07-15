from decimal import Decimal
from pathlib import Path

import pytest

from pdf_number_analyzer.analyzer import analyze_pdf
from pdf_number_analyzer.policy import LITERAL_POLICY


@pytest.mark.e2e
def test_supplied_pdf_expected_results_and_provenance() -> None:
    pdf = Path(__file__).parents[2] / "FY25_Air_Force_Working_Capital_Fund.pdf"
    result = analyze_pdf(pdf)

    assert result.raw_max.candidate.raw_value == Decimal("6000000")
    assert result.raw_max.candidate.page_number == 93
    assert result.raw_max.candidate.token == "$6,000,000"

    assert result.contextual_max.adjusted_value == Decimal("30704100000.0")
    assert result.contextual_max.candidate.page_number == 13
    assert result.contextual_max.candidate.token == "30,704.1"
    assert result.contextual_max.evidence is not None
    assert result.contextual_max.evidence.multiplier == Decimal("1000000")


@pytest.mark.e2e
def test_supplied_pdf_literal_table_policy() -> None:
    pdf = Path(__file__).parents[2] / "FY25_Air_Force_Working_Capital_Fund.pdf"
    result = analyze_pdf(pdf, policy=LITERAL_POLICY)

    assert result.contextual_max.adjusted_value == Decimal("35110000000")
    assert result.contextual_max.candidate.page_number == 13
    assert result.contextual_max.candidate.token == "35,110"
