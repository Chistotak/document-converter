from pathlib import Path

from src.infrastructure.extractors.rtf_extractor import RtfTextExtractor


def test_rtf_extractor_reads_text(tmp_path: Path) -> None:
    source = tmp_path / "sample.rtf"
    source.write_text(r"{\rtf1\ansi This is \b bold\b0 text.}", encoding="utf-8")
    extractor = RtfTextExtractor()

    result = extractor.extract(source)

    assert "This is" in result.text
    assert "bold" in result.text
