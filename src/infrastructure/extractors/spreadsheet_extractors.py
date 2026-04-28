from __future__ import annotations

import csv
from pathlib import Path

from src.application.conversion_service import ConversionError
from src.domain.contracts import ExtractedDocument


class SpreadsheetReadError(ConversionError):
    """Raised when spreadsheet file cannot be parsed."""


def _normalize_row(values: list[str]) -> list[str]:
    normalized = [value.strip() for value in values]
    while normalized and normalized[-1] == "":
        normalized.pop()
    return normalized


def _row_to_line(values: list[str]) -> str:
    return " | ".join(values)


class CsvTextExtractor:
    def extract(self, source_path: Path) -> ExtractedDocument:
        try:
            lines: list[str] = []
            with source_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
                reader = csv.reader(csv_file)
                for row in reader:
                    normalized = _normalize_row([str(cell) for cell in row])
                    if normalized:
                        lines.append(_row_to_line(normalized))
        except Exception as exc:  # noqa: BLE001
            raise SpreadsheetReadError(f"Failed to read CSV file: {source_path}") from exc

        return ExtractedDocument(source=source_path, pages=["\n".join(lines)])


class XlsxTextExtractor:
    def extract(self, source_path: Path) -> ExtractedDocument:
        try:
            from openpyxl import load_workbook
        except Exception as exc:  # noqa: BLE001
            raise SpreadsheetReadError("XLSX conversion requires openpyxl dependency.") from exc

        try:
            workbook = load_workbook(filename=source_path, data_only=True, read_only=True)
            blocks: list[str] = []
            for sheet in workbook.worksheets:
                table_rows: list[list[str]] = []
                for row in sheet.iter_rows(values_only=True):
                    normalized = _normalize_row([str(value) if value is not None else "" for value in row])
                    if normalized:
                        table_rows.append(normalized)
                if table_rows:
                    rows = [f"Sheet: {sheet.title}", *[_row_to_line(row) for row in table_rows]]
                    blocks.append("\n".join(rows))
            workbook.close()
        except Exception as exc:  # noqa: BLE001
            raise SpreadsheetReadError(f"Failed to read XLSX file: {source_path}") from exc

        return ExtractedDocument(source=source_path, pages=blocks)


class XlsTextExtractor:
    def extract(self, source_path: Path) -> ExtractedDocument:
        try:
            import xlrd
        except Exception as exc:  # noqa: BLE001
            raise SpreadsheetReadError("XLS conversion requires xlrd dependency.") from exc

        try:
            workbook = xlrd.open_workbook(str(source_path))
            blocks: list[str] = []
            for sheet in workbook.sheets():
                table_rows: list[list[str]] = []
                for row_idx in range(sheet.nrows):
                    cells = [str(sheet.cell_value(row_idx, col_idx)) for col_idx in range(sheet.ncols)]
                    normalized = _normalize_row(cells)
                    if normalized:
                        table_rows.append(normalized)
                if table_rows:
                    rows = [f"Sheet: {sheet.name}", *[_row_to_line(row) for row in table_rows]]
                    blocks.append("\n".join(rows))
        except Exception as exc:  # noqa: BLE001
            raise SpreadsheetReadError(f"Failed to read XLS file: {source_path}") from exc

        return ExtractedDocument(source=source_path, pages=blocks)
