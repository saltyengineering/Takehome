from decimal import Decimal
from pathlib import Path

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from pdf_number_analyzer.analyzer import analyze_pdf


def _write_text_pdf(path: Path, lines: list[str]) -> None:
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    escaped = [line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for line in lines]
    operations = ["BT", "/F1 12 Tf", "14 TL", "72 720 Td"]
    for index, line in enumerate(escaped):
        if index:
            operations.append("T*")
        operations.append(f"({line}) Tj")
    operations.append("ET")
    stream = DecodedStreamObject()
    stream.set_data("\n".join(operations).encode("latin-1"))
    page[NameObject("/Contents")] = writer._add_object(stream)
    with path.open("wb") as output:
        writer.write(output)


def test_complete_pdf_to_result_pipeline(tmp_path: Path) -> None:
    pdf = tmp_path / "fixture.pdf"
    _write_text_pdf(
        pdf,
        [
            "(Dollars in Millions)",
            "Revenue 12.5",
            "Civilian End Strength 99,999",
            "Narrative amount $2,000,000",
        ],
    )

    result = analyze_pdf(pdf)

    assert result.raw_max.candidate.raw_value == Decimal("2000000")
    assert result.contextual_max.adjusted_value == Decimal("12500000.0")
    assert result.contextual_max.candidate.page_number == 1
    assert result.contextual_max.evidence is not None
    assert result.contextual_max.evidence.source == "page heading"

