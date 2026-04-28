from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class ExtractedDocument:
    source: Path
    pages: list[str]

    @property
    def text(self) -> str:
        return "\n\n".join(page.strip() for page in self.pages if page and page.strip()).strip()


class TextExtractor(Protocol):
    def extract(self, source_path: Path) -> ExtractedDocument:
        ...


class MarkdownFormatter(Protocol):
    def format(self, text: str) -> str:
        ...
