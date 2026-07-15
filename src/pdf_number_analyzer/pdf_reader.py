from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .models import PageText


class PdfExtractionError(ValueError):
    """Raised when a PDF cannot provide analyzable text."""


def extract_pages(path: str | Path) -> list[PageText]:
    pdf_path = Path(path)
    if not pdf_path.is_file():
        raise PdfExtractionError(f"PDF does not exist or is not a file: {pdf_path}")

    try:
        reader = PdfReader(pdf_path)
        if reader.is_encrypted and reader.decrypt("") == 0:
            raise PdfExtractionError(f"PDF is encrypted and requires a password: {pdf_path}")
        pages = [
            PageText(page_number=index, text=page.extract_text() or "")
            for index, page in enumerate(reader.pages, start=1)
        ]
    except PdfExtractionError:
        raise
    except (PdfReadError, OSError, ValueError) as exc:
        raise PdfExtractionError(f"Unable to read PDF {pdf_path}: {exc}") from exc

    if not pages or not any(page.text.strip() for page in pages):
        raise PdfExtractionError(f"PDF contains no extractable text: {pdf_path}")
    return pages

