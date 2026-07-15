from decimal import Decimal

from pdf_number_analyzer.models import PageText
from pdf_number_analyzer.number_parser import parse_page


def values(text: str) -> list[Decimal]:
    return [item.raw_value for item in parse_page(PageText(1, text))]


def test_parses_common_number_formats() -> None:
    assert values("$1,234.50 +42 -7 (19.25) .75") == [
        Decimal("1234.50"),
        Decimal("42"),
        Decimal("-7"),
        Decimal("-19.25"),
        Decimal(".75"),
    ]


def test_marks_percentage_currency_and_suffix() -> None:
    candidates = parse_page(PageText(3, "68% $9.6 billion and $6M"))

    assert candidates[0].is_percentage is True
    assert candidates[1].has_currency_symbol is True
    assert candidates[2].inline_suffix == "M"
    assert candidates[2].token == "$6M"


def test_does_not_parse_number_embedded_in_word() -> None:
    assert values("FY2025 ABC123") == []


def test_unmatched_closing_parenthesis_is_punctuation_not_negative() -> None:
    assert values("between $250,000 and $6,000,000)") == [
        Decimal("250000"),
        Decimal("6000000"),
    ]


def test_grouped_number_before_sentence_period_is_not_truncated() -> None:
    assert values("Largest literal is $6,000,000.") == [Decimal("6000000")]
