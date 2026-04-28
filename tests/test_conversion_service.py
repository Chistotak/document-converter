from pathlib import Path

import pytest

from src.application.conversion_service import (
    ConversionRequest,
    ConversionService,
    EmptyDocumentError,
    SourceFileNotFoundError,
)
from src.domain.contracts import ExtractedDocument


class StubExtractor:
    def __init__(self, pages: list[str]) -> None:
        self._pages = pages

    def extract(self, source_path: Path) -> ExtractedDocument:
        return ExtractedDocument(source=source_path, pages=self._pages)


class StubFormatter:
    def format(self, text: str) -> str:
        return f"formatted::{text}"


def test_conversion_service_happy_path(tmp_path: Path) -> None:
    source = tmp_path / "doc.pdf"
    source.write_bytes(b"placeholder")
    service = ConversionService(extractor=StubExtractor(["Hello world"]), formatter=StubFormatter())

    result = service.convert(ConversionRequest(source_file=source))

    assert result.source_file == source
    assert result.markdown == "formatted::Hello world"


def test_conversion_service_raises_for_missing_file(tmp_path: Path) -> None:
    service = ConversionService(extractor=StubExtractor(["text"]), formatter=StubFormatter())

    with pytest.raises(SourceFileNotFoundError):
        service.convert(ConversionRequest(source_file=tmp_path / "missing.pdf"))


def test_conversion_service_raises_for_empty_text(tmp_path: Path) -> None:
    source = tmp_path / "doc.pdf"
    source.write_bytes(b"placeholder")
    service = ConversionService(extractor=StubExtractor(["", " "]), formatter=StubFormatter())

    with pytest.raises(EmptyDocumentError):
        service.convert(ConversionRequest(source_file=source))
