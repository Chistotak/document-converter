from __future__ import annotations

import re


class HeuristicMarkdownFormatter:
    _ordered_item_re = re.compile(r"^\s*\d+[.)]\s+")
    _unordered_item_re = re.compile(r"^\s*[-*]\s+")
    _section_number_re = re.compile(r"^\d+(?:\.\d+){0,3}[.)]?\s+")

    def format(self, text: str) -> str:
        normalized_lines = [self._normalize_line(line) for line in text.splitlines()]
        blocks = self._tokenize_blocks(normalized_lines)
        rendered = [self._render_block(block) for block in blocks if block]
        return "\n\n".join(part for part in rendered if part).strip()

    def _normalize_line(self, line: str) -> str:
        return re.sub(r"\s+", " ", line.strip())

    def _tokenize_blocks(self, lines: list[str]) -> list[list[str]]:
        blocks: list[list[str]] = []
        current: list[str] = []

        def flush() -> None:
            if current:
                blocks.append(current.copy())
                current.clear()

        for line in lines:
            if not line:
                flush()
                continue

            if self._is_list_item(line):
                flush()
                blocks.append([line])
                continue

            if self._looks_like_heading(line):
                flush()
                blocks.append([line])
                continue

            if self._is_table_row(line):
                if current and all(self._is_table_row(item) for item in current):
                    current.append(line)
                else:
                    flush()
                    current.append(line)
                continue

            if current and any(self._is_table_row(item) for item in current):
                flush()

            current.append(line)

        flush()
        return blocks

    def _render_block(self, block: list[str]) -> str:
        if len(block) == 1 and self._looks_like_heading(block[0]):
            heading = self._strip_section_prefix(block[0])
            if heading.lower().startswith("sheet:"):
                return f"### {heading}"
            return f"## {heading}"

        if len(block) == 1 and self._is_list_item(block[0]):
            return self._render_list_item(block[0])

        if self._is_table_block(block):
            return self._render_markdown_table(block)

        return " ".join(block).strip()

    def _is_list_item(self, line: str) -> bool:
        return bool(self._ordered_item_re.match(line) or self._unordered_item_re.match(line))

    def _looks_like_heading(self, line: str) -> bool:
        words = line.split()
        if len(words) == 0 or len(words) > 12:
            return False

        alpha = [ch for ch in line if ch.isalpha()]
        if not alpha:
            return False

        uppercase_ratio = sum(1 for ch in alpha if ch.isupper()) / len(alpha)
        looks_numbered = bool(self._section_number_re.match(line)) and len(words) <= 8
        looks_like_list_wording = bool(
            self._ordered_item_re.match(line) and len(words) > 1 and words[1][:1].islower()
        )
        short_title = len(line) < 90 and line[-1] not in ".:;!?"
        sheet_heading = line.lower().startswith("sheet:")
        if looks_like_list_wording:
            return False
        return sheet_heading or looks_numbered or (uppercase_ratio > 0.85 and short_title)

    def _is_table_row(self, line: str) -> bool:
        return "|" in line and len([cell for cell in line.split("|") if cell.strip()]) >= 2

    def _is_table_block(self, block: list[str]) -> bool:
        if len(block) < 2 or not all(self._is_table_row(line) for line in block):
            return False
        widths = [len(self._split_table_row(line)) for line in block]
        return len(set(widths)) == 1 and widths[0] >= 2

    def _split_table_row(self, line: str) -> list[str]:
        return [cell.strip() for cell in line.split("|")]

    def _render_markdown_table(self, block: list[str]) -> str:
        rows = [self._split_table_row(line) for line in block]
        header = rows[0]
        separator = ["---"] * len(header)
        body = rows[1:]
        rendered_rows = [header, separator, *body]
        return "\n".join(f"| {' | '.join(row)} |" for row in rendered_rows)

    def _render_list_item(self, line: str) -> str:
        if line.startswith(("-", "*")):
            return line
        return f"- {self._strip_ordered_prefix(line)}"

    def _strip_ordered_prefix(self, line: str) -> str:
        return self._ordered_item_re.sub("", line).strip()

    def _strip_section_prefix(self, line: str) -> str:
        return self._section_number_re.sub("", line).strip()
