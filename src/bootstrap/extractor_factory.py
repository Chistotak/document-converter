from __future__ import annotations

from src.domain.contracts import TextExtractor
from src.infrastructure.extractors.routing_extractor import RoutingTextExtractor


def build_routing_extractor() -> RoutingTextExtractor:
    extractors_by_extension: dict[str, TextExtractor] = {}

    # Import implementations lazily in one place so optional dependencies
    # are resolved only when a specific format is actually used.
    from src.infrastructure.extractors.doc_extractor import DocTextExtractor
    from src.infrastructure.extractors.docx_extractor import DocxTextExtractor
    from src.infrastructure.extractors.pdfplumber_extractor import PdfPlumberTextExtractor
    from src.infrastructure.extractors.rtf_extractor import RtfTextExtractor
    from src.infrastructure.extractors.spreadsheet_extractors import (
        CsvTextExtractor,
        XlsTextExtractor,
        XlsxTextExtractor,
    )

    extractors_by_extension[".pdf"] = PdfPlumberTextExtractor()
    extractors_by_extension[".doc"] = DocTextExtractor()
    extractors_by_extension[".docx"] = DocxTextExtractor()
    extractors_by_extension[".docs"] = DocxTextExtractor()
    extractors_by_extension[".rtf"] = RtfTextExtractor()
    extractors_by_extension[".xlsx"] = XlsxTextExtractor()
    extractors_by_extension[".xls"] = XlsTextExtractor()
    extractors_by_extension[".csv"] = CsvTextExtractor()

    return RoutingTextExtractor(extractors_by_extension=extractors_by_extension)
