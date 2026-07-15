from __future__ import annotations

from decimal import Decimal, InvalidOperation
import re

from .models import NumericCandidate, PageText


_NUMBER_BODY = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+"
NUMBER_PATTERN = re.compile(
    rf"""
    (?<![\w.])
    (?P<token>
        \(\s*(?P<paren_currency>[$€£])?\s*(?P<paren_number>{_NUMBER_BODY})\s*\)
        |
        (?P<sign>[+-])?\s*(?P<currency>[$€£])?\s*(?P<number>{_NUMBER_BODY})
    )
    (?P<suffix>[KMBT])?
    (?!\w|[,.]\d)
    """,
    re.VERBOSE,
)


def parse_page(page: PageText) -> list[NumericCandidate]:
    candidates: list[NumericCandidate] = []
    for line_number, raw_line in enumerate(page.text.splitlines(), start=1):
        line = " ".join(raw_line.split())
        matches = list(NUMBER_PATTERN.finditer(line))
        for match in matches:
            number = match.group("paren_number") or match.group("number")
            normalized = number.replace(",", "")
            if match.group("paren_number") or match.group("sign") == "-":
                normalized = f"-{normalized}"
            try:
                value = Decimal(normalized)
            except InvalidOperation:
                continue

            end = match.end()
            remainder = line[end:]
            candidates.append(
                NumericCandidate(
                    token=match.group(0).strip(),
                    raw_value=value,
                    page_number=page.page_number,
                    line=line,
                    line_number=line_number,
                    start=match.start(),
                    end=end,
                    inline_suffix=match.group("suffix"),
                    has_currency_symbol=bool(
                        match.group("paren_currency") or match.group("currency")
                    ),
                    is_percentage=bool(re.match(r"\s*(?:%|percent\b)", remainder, re.IGNORECASE)),
                )
            )
    return candidates


def parse_pages(pages: list[PageText]) -> list[NumericCandidate]:
    return [candidate for page in pages for candidate in parse_page(page)]
