from pathlib import Path

from src.infrastructure.extractors.spreadsheet_extractors import CsvTextExtractor


def test_csv_extractor_reads_rows(tmp_path: Path) -> None:
    source = tmp_path / "table.csv"
    source.write_text("name,age\nAlice,30\nBob,25\n", encoding="utf-8")
    extractor = CsvTextExtractor()

    result = extractor.extract(source)

    assert "name | age" in result.text
    assert "Alice | 30" in result.text
    assert "Bob | 25" in result.text


def test_csv_extractor_trims_trailing_empty_cells(tmp_path: Path) -> None:
    source = tmp_path / "table.csv"
    source.write_text("name,age,\nAlice,30,\n", encoding="utf-8")
    extractor = CsvTextExtractor()

    result = extractor.extract(source)

    assert "name | age" in result.text
    assert "name | age |" not in result.text
