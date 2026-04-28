from __future__ import annotations

from pathlib import Path

from src.application.conversion_service import ConversionError
from src.domain.contracts import ExtractedDocument


class PdfReadError(ConversionError):
    """Raised when PDF cannot be parsed by extractor."""


class PdfPlumberTextExtractor:
    def extract(self, source_path: Path) -> ExtractedDocument:
        try:
            import pdfplumber
        except Exception as exc:  # noqa: BLE001
            raise PdfReadError("PDF conversion requires pdfplumber dependency.") from exc

        try:
            pages: list[str] = []
            with pdfplumber.open(source_path) as pdf:
                for page in pdf.pages:
                    pages.append(page.extract_text() or "")
        except Exception as exc:  # noqa: BLE001 - normalize 3rd party errors
            raise PdfReadError(f"Failed to read PDF: {source_path}") from exc

        return ExtractedDocument(source=source_path, pages=pages)
