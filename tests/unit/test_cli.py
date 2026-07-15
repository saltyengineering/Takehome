from decimal import Decimal

from pdf_number_analyzer.cli import format_decimal, output_values
from pdf_number_analyzer.analyzer import analyze_pages
from pdf_number_analyzer.models import PageText


def test_output_modes_return_only_requested_numbers() -> None:
    result = analyze_pages(
        [PageText(1, "$2,000,000"), PageText(2, "(Dollars in Millions)\nRevenue 3")]
    )

    assert output_values(result, "both") == (Decimal("2000000"), Decimal("3000000"))
    assert output_values(result, "highest") == (Decimal("3000000"),)


def test_decimal_format_is_plain_and_trimmed() -> None:
    assert format_decimal(Decimal("30704100000.000")) == "30704100000"
    assert format_decimal(Decimal("12.500")) == "12.5"

