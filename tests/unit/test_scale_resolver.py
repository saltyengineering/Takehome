from decimal import Decimal

from pdf_number_analyzer.models import PageText
from pdf_number_analyzer.number_parser import parse_page
from pdf_number_analyzer.scale_resolver import resolve_scale


def evidence_for(text: str, token: str):
    page = PageText(1, text)
    candidate = next(item for item in parse_page(page) if item.token == token)
    return resolve_scale(candidate, page)


def test_inline_suffix_has_highest_priority() -> None:
    evidence = evidence_for("(Dollars in Thousands) allocated $6M", "$6M")
    assert evidence is not None
    assert evidence.multiplier == Decimal("1000000")
    assert evidence.source == "inline suffix"


def test_inline_word_scale() -> None:
    evidence = evidence_for("The budget is $9.6 billion.", "$9.6")
    assert evidence is not None
    assert evidence.multiplier == Decimal("1000000000")
    assert evidence.source == "inline word"


def test_page_heading_applies_to_financial_cell() -> None:
    evidence = evidence_for("(Dollars in Millions)\nTotal Revenue 30,704.1", "30,704.1")
    assert evidence is not None
    assert evidence.multiplier == Decimal("1000000")


def test_page_heading_does_not_apply_to_quantity_row() -> None:
    evidence = evidence_for(
        "(Dollars in Millions)\nNumber of Requisitions1 423,378", "423,378"
    )
    assert evidence is None


def test_page_heading_does_not_apply_to_full_currency_prose() -> None:
    evidence = evidence_for(
        "(Dollars in Thousands)\nProjects cost $6,000,000)", "$6,000,000"
    )
    assert evidence is None


def test_page_heading_does_not_apply_to_year_or_percentage() -> None:
    text = "(Dollars in Millions)\nFY 2025 rate 68%"
    assert evidence_for(text, "2025") is None
    assert evidence_for(text, "68") is None

