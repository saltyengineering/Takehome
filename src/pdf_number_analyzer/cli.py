from __future__ import annotations

import argparse
from decimal import Decimal
import logging
from pathlib import Path
from typing import Sequence

from .analyzer import AnalysisError, analyze_pdf
from .models import EvaluatedCandidate
from .pdf_reader import PdfExtractionError
from .policy import POLICIES, get_policy


LOGGER = logging.getLogger("pdf_number_analyzer")


def format_decimal(value: Decimal) -> str:
    rendered = format(value, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return "0" if rendered in {"-0", ""} else rendered


def output_values(result, mode: str) -> tuple[Decimal, ...]:
    raw = result.raw_max.candidate.raw_value
    contextual = result.contextual_max.adjusted_value
    if mode == "both":
        return raw, contextual
    return (max(raw, contextual),)


def _log_candidate(label: str, item: EvaluatedCandidate, *, raw: bool = False) -> None:
    evidence = item.evidence
    value = item.candidate.raw_value if raw else item.adjusted_value
    LOGGER.info(
        "%s value=%s raw=%s multiplier=%s page=%d token=%r source=%s context=%r",
        label,
        format_decimal(value),
        format_decimal(item.candidate.raw_value),
        format_decimal(item.multiplier),
        item.candidate.page_number,
        item.candidate.token,
        evidence.source if evidence else "none",
        item.candidate.line,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find the greatest raw and context-adjusted numbers in a PDF."
    )
    parser.add_argument("pdf", type=Path, help="path to a text-based PDF")
    parser.add_argument(
        "--mode",
        choices=("both", "highest"),
        default="both",
        help="print raw and contextual maxima, or only the greater value (default: both)",
    )
    parser.add_argument(
        "--log-level",
        choices=("DEBUG", "INFO", "WARNING", "ERROR"),
        default="INFO",
        help="stderr provenance verbosity (default: INFO)",
    )
    parser.add_argument(
        "--context-policy",
        choices=tuple(POLICIES),
        default="semantic",
        help=(
            "semantic respects conflicting row-unit signals; literal applies a "
            "scoped heading mechanically (default: semantic)"
        ),
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(levelname)s %(message)s")
    try:
        result = analyze_pdf(args.pdf, policy=get_policy(args.context_policy))
    except (PdfExtractionError, AnalysisError) as exc:
        LOGGER.error("%s", exc)
        return 2

    _log_candidate("raw_max", result.raw_max, raw=True)
    _log_candidate("contextual_max", result.contextual_max)
    for value in output_values(result, args.mode):
        print(format_decimal(value))
    return 0
