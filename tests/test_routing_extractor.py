from pathlib import Path

import pytest

from src.application.conversion_service import UnsupportedFormatError
from src.domain.contracts import ExtractedDocument
from src.infrastructure.extractors.routing_extractor import RoutingTextExtractor


class StubExtractor:
    def __init__(self, marker: str) -> None:
        self._marker = marker

    def extract(self, source_path: Path) -> ExtractedDocument:
        return ExtractedDocument(source=source_path, pages=[self._marker])


def test_routes_by_extension(tmp_path: Path) -> None:
    source = tmp_path / "file.docx"
    source.write_text("placeholder", encoding="utf-8")
    routing = RoutingTextExtractor(
        {
            ".docx": StubExtractor("docx-ok"),
            ".pdf": StubExtractor("pdf-ok"),
        }
    )

    result = routing.extract(source)

    assert result.text == "docx-ok"


def test_routes_rtf_extension(tmp_path: Path) -> None:
    source = tmp_path / "file.rtf"
    source.write_text("placeholder", encoding="utf-8")
    routing = RoutingTextExtractor({".rtf": StubExtractor("rtf-ok")})

    result = routing.extract(source)

    assert result.text == "rtf-ok"


def test_raises_for_unsupported_extension(tmp_path: Path) -> None:
    source = tmp_path / "file.txt"
    source.write_text("placeholder", encoding="utf-8")
    routing = RoutingTextExtractor({".pdf": StubExtractor("pdf-ok")})

    with pytest.raises(UnsupportedFormatError):
        routing.extract(source)
