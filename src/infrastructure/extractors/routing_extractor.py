from __future__ import annotations

from pathlib import Path

from src.application.conversion_service import UnsupportedFormatError
from src.domain.contracts import ExtractedDocument, TextExtractor


class RoutingTextExtractor:
    def __init__(self, extractors_by_extension: dict[str, TextExtractor]) -> None:
        self._extractors_by_extension = {
            extension.lower(): extractor for extension, extractor in extractors_by_extension.items()
        }

    def extract(self, source_path: Path) -> ExtractedDocument:
        extension = source_path.suffix.lower()
        extractor = self._extractors_by_extension.get(extension)
        if extractor is None:
            supported = ", ".join(sorted(self._extractors_by_extension))
            raise UnsupportedFormatError(
                f"Unsupported file format '{extension or '<none>'}'. Supported: {supported}"
            )
        return extractor.extract(source_path)
