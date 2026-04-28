from __future__ import annotations

import tempfile
from pathlib import Path

from src.application.conversion_service import ConversionError
from src.domain.contracts import ExtractedDocument


class DocReadError(ConversionError):
    """Raised when legacy DOC cannot be parsed."""


class DocTextExtractor:
    def extract(self, source_path: Path) -> ExtractedDocument:
        try:
            import win32com.client  # type: ignore[import-untyped]
        except Exception as exc:  # noqa: BLE001 - provide actionable error
            raise DocReadError(
                "DOC conversion requires pywin32 and Microsoft Word installed on Windows."
            ) from exc

        temp_output = Path(tempfile.gettempdir()) / f"{source_path.stem}.txt"
        word = None
        document = None
        try:
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            document = word.Documents.Open(str(source_path))
            document.SaveAs(str(temp_output), FileFormat=2)  # wdFormatText
            text = temp_output.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:  # noqa: BLE001 - normalize COM errors
            raise DocReadError(f"Failed to read DOC file: {source_path}") from exc
        finally:
            if document is not None:
                document.Close(False)
            if word is not None:
                word.Quit()
            if temp_output.exists():
                temp_output.unlink()

        return ExtractedDocument(source=source_path, pages=[text])
