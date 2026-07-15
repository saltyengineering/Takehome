# AGENTS.md

## Project objective

Build a self-contained Python program that analyzes a PDF and reports:

1. the greatest raw number printed in the document; and
2. the greatest adjusted value after applying nearby natural-language scale guidance such as `thousand`, `million`, `billion`, or compact suffixes such as `$6M`.

The supplied document is `FY25_Air_Force_Working_Capital_Fund.pdf`. The solution must also generalize to similar text-based PDFs and must not hardcode answers or page numbers from this document.

## Output contract

- `--mode both` writes exactly two numbers to stdout, one per line: raw maximum first, context-adjusted maximum second.
- `--mode highest` writes exactly one number to stdout: the greater of the raw and context-adjusted maxima.
- Candidate provenance must be logged to stderr, not mixed into the returned stdout values.
- Keep the default mode as `both` so neither requested analysis is silently discarded.

## Non-negotiable constraints

- Runtime behavior must be fully offline and must not call external APIs.
- Target Python 3.11 or newer. Keep the dependency set small; prefer `pypdf` for extraction and the standard library for parsing and the CLI.
- Use `Decimal` for parsed and adjusted numeric values. Do not use binary floating point for comparisons.
- Keep extraction, token parsing, contextual scale resolution, analysis, and presentation in separate modules.
- Every reported result must retain provenance: original token, page number, surrounding text, raw value, multiplier, adjusted value, and the reason/source for the multiplier.
- Do not add production rules containing exact labels copied from the supplied acceptance PDF. General measurement heuristics belong in a replaceable `ScalePolicy`; document-family tailoring must be supplied through that interface.
- Inline units have priority over same-line and leading page/table guidance. Compact same-line headings must not leak into unrelated later sections.
- Parenthesized values are negative in financial contexts. Preserve signs during parsing; “greatest” means the greatest signed value, not greatest magnitude.
- The CLI must return a nonzero exit code and a useful error for missing, unreadable, encrypted, or textless PDFs.
- Normal analysis of the supplied PDF must complete in under one minute on a typical development machine.

## Intended module boundaries

- `models.py`: immutable domain records for pages, numeric candidates, scale evidence, and final results.
- `pdf_reader.py`: PDF validation and per-page text extraction only.
- `number_parser.py`: locale-limited numeric token discovery and normalization only.
- `scale_resolver.py`: inline and contextual unit detection, scope, precedence, and exclusions.
- `analyzer.py`: orchestrates extraction, parsing, adjustment, and maximum selection.
- `cli.py`: argument handling, human-readable/JSON output, and exit codes.

Code may refine these names, but preserve the boundaries so individual policies can be changed independently.

## Scale-resolution policy

Use the narrowest reliable evidence first:

1. inline unit or suffix attached to the number (`$9.6 billion`, `$6M`);
2. the number's own line or table row/column context;
3. a nearby table heading such as `(Dollars in Millions)`;
4. a leading page/table heading, according to the selected compatibility policy.

Record which rule was selected. The default `semantic` policy uses general row-unit signals; the `literal` policy mechanically applies structurally scoped headings. Keep policy rules data-driven and testable rather than embedding them in the CLI or PDF reader.

## Testing requirements

- Put fast focused tests under `tests/unit/` and pipeline tests under `tests/integration/`.
- Unit-test numeric syntax: commas, decimals, signs, currency symbols, parentheses, percentages, compact suffixes, malformed tokens, and boundary cases.
- Unit-test scale precedence, headings, inline prose, candidate exclusions, and ambiguous context.
- Integration-test a small generated or committed PDF fixture so PDF extraction through final result is exercised without relying only on mocked page text.
- Include a marked end-to-end test for the supplied PDF that checks both result values and provenance. Keep it separable from the default fast test suite if repository size or runtime becomes an issue.
- Every bug fix must add a regression test.
- Before handoff, run the unit suite, integration suite, the CLI against the supplied PDF, and any configured lint/type checks.

## Working conventions

- Keep sample/fixture data minimal and deterministic.
- Do not commit generated extraction output, virtual environments, caches, or secrets.
- Document setup, commands, output fields, assumptions, known limitations, and the contextual-scaling heuristic in `README.md`.
- Favor readable heuristics that can be explained in an interview over opaque complexity.
- Treat the supplied PDF as an acceptance case, not as the source of hardcoded special cases.
