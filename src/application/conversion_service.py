from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.domain.contracts import MarkdownFormatter, TextExtractor


class ConversionError(Exception):
    """Base error for conversion flow."""


class SourceFileNotFoundError(ConversionError):
    """Raised when input file is missing."""


class EmptyDocumentError(ConversionError):
    """Raised when extracted text is empty."""


class UnsupportedFormatError(ConversionError):
    """Raised when source file extension is unsupported."""


@dataclass(frozen=True)
class ConversionRequest:
    source_file: Path
    output_md: Path | None = None


@dataclass(frozen=True)
class ConversionResult:
    source_file: Path
    markdown: str
    output_md: Path | None


class ConversionService:
    def __init__(self, extractor: TextExtractor, formatter: MarkdownFormatter) -> None:
        self._extractor = extractor
        self._formatter = formatter

    def convert(self, request: ConversionRequest) -> ConversionResult:
        source_file = request.source_file
        if not source_file.exists():
            raise SourceFileNotFoundError(f"Source file not found: {source_file}")

        document = self._extractor.extract(source_file)
        raw_text = document.text
        if not raw_text.strip():
            raise EmptyDocumentError(f"Document does not contain readable text: {source_file}")

        markdown = self._formatter.format(raw_text)
        return ConversionResult(
            source_file=source_file,
            markdown=markdown,
            output_md=request.output_md,
        )
