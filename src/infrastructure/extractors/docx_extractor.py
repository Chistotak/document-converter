from __future__ import annotations

from pathlib import Path

from src.application.conversion_service import ConversionError
from src.domain.contracts import ExtractedDocument


class DocxReadError(ConversionError):
    """Raised when DOCX/DOCS cannot be parsed."""


class DocxTextExtractor:
    def extract(self, source_path: Path) -> ExtractedDocument:
        try:
            from docx import Document
        except Exception as exc:  # noqa: BLE001
            raise DocxReadError("DOCX/DOCS conversion requires python-docx dependency.") from exc

        try:
            document = Document(source_path)
            paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        except Exception as exc:  # noqa: BLE001 - normalize 3rd party errors
            raise DocxReadError(f"Failed to read DOCX/DOCS file: {source_path}") from exc

        return ExtractedDocument(source=source_path, pages=["\n".join(paragraphs)])
