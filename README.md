# PDF Number Analyzer

This offline Python CLI finds the greatest literal number in a text-based PDF and the greatest value after applying natural-language scales such as thousands, millions, and billions. Two answers are provided because the assignment had some ambiguous language around whether the greatest overall, or both the greatest raw and greatest contextual number were required.

## Requirements and setup

- Python 3.11 or newer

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

Choose how broad table headings interact with row labels:

```powershell
# Default: a row label that clearly signals another measurement dimension wins.
python -m pdf_number_analyzer .\FY25_Air_Force_Working_Capital_Fund.pdf --context-policy semantic

# Mechanical: the structurally scoped table heading applies to every eligible cell.
python -m pdf_number_analyzer .\FY25_Air_Force_Working_Capital_Fund.pdf --context-policy literal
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

With `--context-policy literal`, the highest contextual value is `35110000000`: the page 13 heading applies to the `35,110` Civilian End Strength cell. The semantic policy leaves that count unscaled and selects `30,704.1` million in Total Revenue instead. This ambiguity is explicit rather than hidden in document-specific rules.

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

Scale evidence is applied from narrowest to broadest: an inline suffix or word, a same-line heading, then a leading page/table heading. Compact headings embedded in a row, such as `($M)`, apply only to that row instead of leaking into unrelated tables later on the page.

The default semantic policy uses general measurement signals such as `strength`, `quantity`, `hours`, or `percent`; it contains no labels copied verbatim from the supplied document. The literal policy disables row-label compatibility filtering. For another document family, callers can construct a `ScalePolicy` with different regular-expression patterns and pass it to `analyze_pdf` without modifying extraction, parsing, or analysis code.

## Limitations

- The PDF must contain extractable text; scanned image-only PDFs require an OCR stage that is intentionally outside this solution.
- Number parsing assumes English-style separators (`1,234.56`).
- Structural heading scope and semantic row classification remain explainable heuristics. Choose the literal policy or supply a custom `ScalePolicy` when a document family uses different conventions.
