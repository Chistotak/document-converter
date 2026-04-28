from __future__ import annotations

from pathlib import Path

from src.application.conversion_service import ConversionError
from src.domain.contracts import ExtractedDocument


class RtfReadError(ConversionError):
    """Raised when RTF file cannot be parsed."""


class RtfTextExtractor:
    def extract(self, source_path: Path) -> ExtractedDocument:
        try:
            from striprtf.striprtf import rtf_to_text
        except Exception as exc:  # noqa: BLE001
            raise RtfReadError("RTF conversion requires striprtf dependency.") from exc

        try:
            raw_rtf = source_path.read_text(encoding="utf-8", errors="ignore")
            text = rtf_to_text(raw_rtf)
        except Exception as exc:  # noqa: BLE001
            raise RtfReadError(f"Failed to read RTF file: {source_path}") from exc

        return ExtractedDocument(source=source_path, pages=[text])
