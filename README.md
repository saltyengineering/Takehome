# PDF Number Analyzer

This offline Python CLI finds the greatest literal number in a text-based PDF and the greatest value after applying natural-language scales such as thousands, millions, and billions.

## Requirements and setup

- Python 3.11 or newer
- No accounts, API keys, network services, OCR tools, or external APIs

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Run

Return two numbers—the greatest raw number followed by the greatest context-adjusted value:

```powershell
python -m pdf_number_analyzer .\FY25_Air_Force_Working_Capital_Fund.pdf --mode both
```

Return only the greater of those two results:

```powershell
python -m pdf_number_analyzer .\FY25_Air_Force_Working_Capital_Fund.pdf --mode highest
```

Standard output contains only the requested number or numbers, one per line. Provenance is logged separately to standard error. Use `--log-level WARNING` when provenance logs are not wanted.

Expected supplied-document output for `--mode both`:

```text
6000000
30704100000
```

Expected output for `--mode highest`:

```text
30704100000
```

## Tests

Run the fast unit and small-PDF integration tests:

```powershell
pytest
```

Run the full supplied-PDF acceptance test separately:

```powershell
pytest -m e2e
```

## Approach

The pipeline separates PDF extraction, number parsing, contextual scale resolution, maximum selection, and CLI presentation. Values use `Decimal`, and each candidate retains its page, source line, original token, multiplier, and scale evidence.

Scale evidence is applied from narrowest to broadest: an inline suffix or word, a same-line heading, then a compatible page heading. Conservative exclusions prevent monetary table headings from multiplying fiscal years, percentages, quantities, manpower values, or fully written currency amounts in narrative prose.

## Limitations

- The PDF must contain extractable text; scanned image-only PDFs require an OCR stage that is intentionally outside this solution.
- Number parsing assumes English-style separators (`1,234.56`).
- Context resolution is an explainable heuristic. Ambiguous candidates remain unadjusted rather than receiving a speculative multiplier.
